"""
Calos WP-Vault Manager - Local HTTP Server & REST API
Runs natively with zero external dependencies on port 8090.
"""

import os
import sys
import json
import mimetypes
from http.server import HTTPServer, BaseHTTPRequestHandler
from socketserver import ThreadingMixIn
import urllib.parse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WEB_DIR = os.path.join(BASE_DIR, "web")
BACKUPS_DIR = os.path.join(BASE_DIR, "WP-Vault-Backups")

# Import engine
sys.path.insert(0, BASE_DIR)
from engine.backup_engine import BackupEngine

engine = BackupEngine()

class ThreadedHTTPServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True

class VaultHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Clean terminal logging
        pass

    def _send_json(self, data, status=200):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self):
        content_len = int(self.headers.get("Content-Length", 0))
        if content_len > 0:
            raw = self.rfile.read(content_len)
            return json.loads(raw.decode("utf-8"))
        return {}

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        # 1. API: Status
        if path == "/api/status":
            sites = engine.get_sites()
            backups = engine.get_backups_list()
            total_size_mb = sum(b.get("size_mb", 0) for b in backups)
            last_date = backups[0]["date"] if backups else "Nessuno"

            self._send_json({
                "sites_count": len(sites),
                "backups_count": len(backups),
                "total_storage_mb": round(total_size_mb, 1),
                "last_backup_date": last_date,
                "retention_limit": engine.get_settings().get("retention_count", 3)
            })
            return

        # 2. API: Sites list
        if path == "/api/sites":
            self._send_json(engine.get_sites())
            return

        # 3. API: Backups list
        if path == "/api/backups":
            self._send_json(engine.get_backups_list())
            return

        # 4. API: Settings
        if path == "/api/settings":
            self._send_json(engine.get_settings())
            return

        # 5. API: Job status
        if path.startswith("/api/jobs/"):
            job_id = path.replace("/api/jobs/", "")
            job = engine.get_job(job_id)
            if job:
                self._send_json(job)
            else:
                self._send_json({"error": "Job non trovato"}, 404)
            return

        # 6. File Download
        if path.startswith("/download/"):
            fname = urllib.parse.unquote(path.replace("/download/", ""))
            safe_name = os.path.basename(fname)
            file_path = None

            # Search in BACKUPS_DIR and all site subdirectories
            for base in [BACKUPS_DIR, os.path.join(BASE_DIR, "backups")]:
                if not os.path.exists(base):
                    continue
                for root, dirs, files in os.walk(base):
                    if safe_name in files:
                        file_path = os.path.join(root, safe_name)
                        break
                if file_path:
                    break

            if file_path and os.path.exists(file_path):
                file_size = os.path.getsize(file_path)
                self.send_response(200)
                self.send_header("Content-Type", "application/zip")
                self.send_header("Content-Disposition", f'attachment; filename="{safe_name}"')
                self.send_header("Content-Length", str(file_size))
                self.end_headers()

                with open(file_path, "rb") as f:
                    while chunk := f.read(65536):
                        self.wfile.write(chunk)
                return
            else:
                self.send_response(404)
                self.end_headers()
                self.wfile.write(b"File non trovato")
                return

        # 7. Static UI Files
        if path == "/" or path == "/index.html":
            file_path = os.path.join(WEB_DIR, "index.html")
            if os.path.exists(file_path):
                with open(file_path, "rb") as f:
                    content = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(content)))
                self.end_headers()
                self.wfile.write(content)
                return

        # Static fallback
        clean_path = path.lstrip("/")
        candidate = os.path.join(WEB_DIR, clean_path)
        if os.path.exists(candidate) and os.path.isfile(candidate):
            mime_type, _ = mimetypes.guess_type(candidate)
            mime_type = mime_type or "application/octet-stream"
            with open(candidate, "rb") as f:
                content = f.read()
            self.send_response(200)
            self.send_header("Content-Type", mime_type)
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
            return

        self.send_response(404)
        self.end_headers()
        self.wfile.write(b"404 Not Found")

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        # 1. API: Save Site
        if path == "/api/sites":
            data = self._read_json_body()
            saved = engine.upsert_site(data)
            self._send_json({"success": True, "site": saved})
            return

        # 2. API: Test Connection
        if path == "/api/test-connection":
            data = self._read_json_body()
            result = engine.test_ftp_connection(data)
            self._send_json(result)
            return

        # 3. API: Start Backup for Single Site
        if path.startswith("/api/backup/"):
            site_id = path.replace("/api/backup/", "")
            try:
                job_id = engine.start_backup_job(site_id)
                self._send_json({"success": True, "job_id": job_id})
            except Exception as e:
                self._send_json({"success": False, "error": str(e)}, 500)
            return

        # 4. API: Save Settings
        if path == "/api/settings":
            data = self._read_json_body()
            engine.save_settings(data)
            self._send_json({"success": True})
            return

        self.send_response(404)
        self.end_headers()

    def do_DELETE(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        # 1. API: Delete Site
        if path.startswith("/api/sites/"):
            site_id = path.replace("/api/sites/", "")
            engine.delete_site(site_id)
            self._send_json({"success": True})
            return

        # 2. API: Delete Backup
        if path.startswith("/api/backups/"):
            fname = urllib.parse.unquote(path.replace("/api/backups/", ""))
            ok = engine.delete_backup_file(fname)
            self._send_json({"success": ok})
            return

        self.send_response(404)
        self.end_headers()

def run_server(port=8090):
    server_address = ("127.0.0.1", port)
    httpd = ThreadedHTTPServer(server_address, VaultHandler)
    print(f"================================================================")
    print(f"CALOS WP-VAULT MANAGER - SERVER LOCALE ATTIVO")
    print(f"URL interfaccia: http://localhost:{port}")
    print(f"Archivi salvataggio: {BACKUPS_DIR}")
    print(f"================================================================")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nArresto server...")
        httpd.server_close()

if __name__ == "__main__":
    port = 8090
    if len(sys.argv) > 1 and sys.argv[1].isdigit():
        port = int(sys.argv[1])
    run_server(port)
