#!/bin/sh
# test site: setup.sh <test dir> <package out dir> <site public dir>   (PHP on :8771, mail catcher on :2525, studio password "test-pass-123")
T="$1"; OUT="$2"; SITE="$3"; H="$(cd "$(dirname "$0")" && pwd)"
pkill -f "smtp.py" 2>/dev/null; pkill -f "127.0.0.1:8771" 2>/dev/null
rm -rf "$T"; mkdir -p "$T/root/api" "$T/root/_private"
cp "$SITE/api/lib.php" "$T/root/api/"; cp "$OUT/upload/api/resources.php" "$T/root/api/"
cp -r "$OUT/private/_private/resources" "$T/root/_private/resources"
printf "<?php return ['smtp' => ['host' => '127.0.0.1', 'port' => 2525, 'secure' => 'none', 'user' => '', 'pass' => '']];\n" > "$T/root/api/config.php"
printf "<?php return ['studio_password' => 'test-pass-123', 'site' => 'http://localhost:8771'];\n" > "$T/root/_private/resources/config.php"
(python3 "$H/smtp.py" "$T" >/dev/null 2>&1 &)
(ROOT="$T/root" PKG="$OUT/upload" SITE="$SITE" php -d opcache.enable=0 -d opcache.enable_cli=0 -S 127.0.0.1:8771 -t "$T/root" "$H/router.php" >"$T/php.log" 2>&1 &)
sleep 1.5; curl -s -o /dev/null -w "test site: %{http_code}\n" "http://localhost:8771/api/resources.php?a=state"
