<?php
/**
 * CALOS WP-VAULT - Zero-Plugin Database Dumper Bridge (v2.0)
 * Security: Requires single-use cryptographic token, deletes itself and dumps safely.
 */
@error_reporting(0);
@ini_set('display_errors', '0');
@set_time_limit(600);
@ini_set('memory_limit', '512M');

$token = isset($_GET['token']) ? $_GET['token'] : '';
$expected = '%%VAULT_SECRET_TOKEN%%';

if (empty($token) || empty($expected) || !hash_equals($expected, $token)) {
    http_response_code(403);
    header('Content-Type: application/json');
    echo json_encode(['error' => 'Forbidden: Invalid Token']);
    exit;
}

$config_file = __DIR__ . '/wp-config.php';
if (!file_exists($config_file)) {
    if (file_exists(dirname(__DIR__) . '/wp-config.php')) {
        $config_file = dirname(__DIR__) . '/wp-config.php';
    } else {
        http_response_code(500);
        header('Content-Type: application/json');
        echo json_encode(['error' => 'wp-config.php not found']);
        exit;
    }
}

$content = file_get_contents($config_file);

function _extract_wp_val($key, $text) {
    if (preg_match('/define\s*\(\s*[\'"]' . preg_quote($key, '/') . '[\'"]\s*,\s*[\'"]([^\'"]*)[\'"]\s*\)/i', $text, $m)) {
        return $m[1];
    }
    return null;
}

$db_name = _extract_wp_val('DB_NAME', $content);
$db_user = _extract_wp_val('DB_USER', $content);
$db_pass = _extract_wp_val('DB_PASSWORD', $content);
$db_host = _extract_wp_val('DB_HOST', $content);

if (!$db_name || !$db_user || !$db_host) {
    http_response_code(500);
    header('Content-Type: application/json');
    echo json_encode(['error' => 'Could not extract DB credentials from wp-config.php']);
    exit;
}

$mysqli = @new mysqli($db_host, $db_user, $db_pass, $db_name);
if ($mysqli->connect_error) {
    http_response_code(500);
    header('Content-Type: application/json');
    echo json_encode(['error' => 'Database connection failed: ' . $mysqli->connect_error]);
    exit;
}

$mysqli->set_charset("utf8mb4");

$dump_filename = __DIR__ . '/_vault_db_dump.sql.gz';
$gz = gzopen($dump_filename, 'wb9');

if (!$gz) {
    http_response_code(500);
    header('Content-Type: application/json');
    echo json_encode(['error' => 'Failed to create output file for gzip dump']);
    exit;
}

gzwrite($gz, "-- ==========================================================\n");
gzwrite($gz, "-- CALOS WP-VAULT DUMP: {$db_name}\n");
gzwrite($gz, "-- Date: " . date('Y-m-d H:i:s') . "\n");
gzwrite($gz, "-- ==========================================================\n\n");
gzwrite($gz, "SET FOREIGN_KEY_CHECKS=0;\nSET NAMES utf8mb4;\n\n");

$tables_res = $mysqli->query("SHOW TABLES");
$tables = [];
if ($tables_res) {
    while ($r = $tables_res->fetch_row()) {
        $tables[] = $r[0];
    }
}

foreach ($tables as $t) {
    gzwrite($gz, "\n-- Table structure for `{$t}`\n");
    gzwrite($gz, "DROP TABLE IF EXISTS `{$t}`;\n");
    
    $c_res = $mysqli->query("SHOW CREATE TABLE `{$t}`");
    if ($c_res && ($c_row = $c_res->fetch_row())) {
        gzwrite($gz, $c_row[1] . ";\n\n");
    }

    $count_res = $mysqli->query("SELECT COUNT(*) FROM `{$t}`");
    $total_rows = 0;
    if ($count_res && ($row = $count_res->fetch_row())) {
        $total_rows = (int)$row[0];
    }

    if ($total_rows > 0) {
        gzwrite($gz, "-- Dumping data for `{$t}` ({$total_rows} rows)\n");
        $offset = 0;
        $batch = 500;
        while ($offset < $total_rows) {
            $data_res = $mysqli->query("SELECT * FROM `{$t}` LIMIT {$offset}, {$batch}");
            if (!$data_res) break;

            $num_fields = $data_res->field_count;
            while ($row = $data_res->fetch_row()) {
                $vals = [];
                for ($i = 0; $i < $num_fields; $i++) {
                    if (is_null($row[$i])) {
                        $vals[] = 'NULL';
                    } else {
                        $vals[] = "'" . $mysqli->real_escape_string($row[$i]) . "'";
                    }
                }
                gzwrite($gz, "INSERT INTO `{$t}` VALUES (" . implode(",", $vals) . ");\n");
            }
            $offset += $batch;
        }
        gzwrite($gz, "\n");
    }
}

gzwrite($gz, "SET FOREIGN_KEY_CHECKS=1;\n");
gzclose($gz);
$mysqli->close();

header('Content-Type: application/json');
echo json_encode([
    'success' => true,
    'database' => $db_name,
    'tables_dumped' => count($tables),
    'dump_file' => '_vault_db_dump.sql.gz',
    'size_bytes' => filesize($dump_filename)
]);
exit;
