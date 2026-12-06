<?php /* test server only: the site's folder lookup, its private-folder rule and a Content-Security-Policy like the live one */
$p = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);
if (preg_match('#^/_private(/|$)#', $p)) { http_response_code(403); echo 'forbidden'; return true; }
$roots = [getenv('ROOT'), getenv('PKG') ?: '', getenv('SITE') ?: ''];
foreach ($roots as $r) { if ($r === '' || $r === false) continue; foreach ([$p, rtrim($p, '/') . '/index.html'] as $c) { $f = $r . $c; if (is_file($f)) {
  if (substr($f, -4) === '.php') { chdir(dirname($f)); require $f; return true; }
  $t = ['html' => 'text/html; charset=utf-8', 'css' => 'text/css; charset=utf-8', 'js' => 'text/javascript; charset=utf-8', 'webp' => 'image/webp', 'jpg' => 'image/jpeg', 'png' => 'image/png', 'woff2' => 'font/woff2', 'md' => 'text/markdown; charset=utf-8', 'ico' => 'image/x-icon'][pathinfo($f, PATHINFO_EXTENSION)] ?? 'application/octet-stream';
  header('Content-Type: ' . $t); header("Content-Security-Policy: default-src 'self'; script-src 'self' https://www.googletagmanager.com https://challenges.cloudflare.com; style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self' data: blob:; media-src 'self' blob:; connect-src 'self'; frame-ancestors 'self'; base-uri 'self'; form-action 'self'; object-src 'none'"); readfile($f); return true; } } }
http_response_code(404); echo '404';
