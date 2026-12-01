[Leggi in Italiano](README.it.md)

# WP-Vault Manager

![Preview](docs/images/preview.jpg)

A lightweight Python and web-based WordPress backup orchestrator designed for NAS and local servers.

## Features

- **Web Control Panel (`web/index.html`):** Manage WordPress sites, trigger backups, and view status.
- **Backup Engine (`engine/backup_engine.py`):** Automated site archiving and database dumping (`dumper/`).
- **Zero-Database Config:** Uses simple JSON files (`data/sites.example.json`, `data/settings.example.json`).

## Requirements

- Python 3.9+

## Quick Start

1. Copy `data/sites.example.json` to `data/sites.json` and `data/settings.example.json` to `data/settings.json`.
2. Start the local server:
   ```bash
   python server.py
   ```
   Or run `AVVIA_DEMO_LOCALE.bat` on Windows.
3. Run tests:
   ```bash
   pytest tests/
   ```

## License

MIT

## Evolution & Changelog

- **Phase 1 — Backup & Dump Engine:** Automated WordPress file archiving and database dumper.
- **Phase 2 — Web Control Panel (`v1.0.0`):** Added zero-database JSON configuration and browser-based management UI (`web/index.html`).
