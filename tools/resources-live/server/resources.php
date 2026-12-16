<?php
/* Collaborative Architecture · the restricted areas of Resources (Client, Architect on Record, Consultants, Project Resources: Client,
   Consultant, Contracting Agency, Supplier / Vendor, and Studio). Every area has its own access codes: a code opens only the area it
   was issued for (Project Resources, 16 December 2026).
   One program for the sign-in, the access codes, the documents and the records. It uses the form handlers' shared code (lib.php)
   and their private folder. Rules: the studio's access protocol, final rules of 5 December 2026.

   Settings (the studio password) are in the private folder, in resources/config.php. Without a password there, the Studio sign-in
   refuses everyone, so no code can be issued and every restricted area stays closed.
   Documents are in the private folder too (resources/docs/), listed in manifest.json with the SHA-256 of every file. */

declare(strict_types=1);
require __DIR__ . '/lib.php';
date_default_timezone_set('Asia/Kolkata');

const RES_AREAS = ['client' => 'Client Resources', 'aor' => 'Architect on Record / Resident Architect', 'cons' => 'Consultants / Research Collaborators',
    'pclient' => 'Project Resources · Client', 'pcons' => 'Project Resources · Consultant', 'pcontr' => 'Project Resources · Contracting Agency', 'psupp' => 'Project Resources · Supplier / Vendor',
    'pclient2' => 'Project Resources · Client · Restricted', 'pcons2' => 'Project Resources · Consultant · Restricted',
    'studio' => 'Studio Resources'];
const RES_HASH  = ['client' => 'client', 'aor' => 'architect-on-record', 'cons' => 'consultants',
    'pclient' => 'project-client', 'pcons' => 'project-consultant', 'pcontr' => 'project-contracting-agency', 'psupp' => 'project-supplier',
    'pclient2' => 'project-client', 'pcons2' => 'project-consultant', 'studio' => 'studio'];
const RES_ISSUE = ['client', 'aor', 'cons', 'pclient', 'pcons', 'pcontr', 'psupp', 'pclient2', 'pcons2'];   // the areas a studio member can issue a code for
/* restricted sections inside a part (17 December 2026): a second key from the studio opens one, only together with the person's
   access code for the part and for the same email. The key is valid for 7 days; the section closes whenever the part does. */
const RES_INNER = ['pclient2' => 'pclient', 'pcons2' => 'pcons'];
const RES_INNER_DAYS = 7;
const RES_CODE_HOURS = 24;          // an access code, and the access it gives
const RES_IDLE = 1800;              // a session ends after 30 minutes without activity
const RES_STUDIO_HOURS = 12;        // a studio session, at most
const RES_TRIES = 5;                // wrong attempts for one email before the pause
const RES_TRIES_IP = 20;            // and from one connection, whatever the emails (an office shares one address)
const RES_PAUSE = 900;              // the pause: 15 minutes
const RES_TICKET = 900;             // a download link: 15 minutes
const RES_FETCHES = 3;              // and three fetches, so a company's gateway can inspect the file first
const RES_COOKIE = 'ca_res';

function res_dirs(): array {
    $a = [ca_storage('resources'), dirname(__DIR__) . '/_private/resources'];
    return array_values(array_unique($a));
}
function res_cfg(): array {
    static $c = null; if ($c !== null) return $c;
    $c = ['studio_password' => '', 'studio_domain' => 'collaborativearchitecture.com', 'notify' => 'enquiry@collaborativearchitecture.com', 'site' => 'https://collaborativearchitecture.com'];
    foreach (res_dirs() as $d) { $f = $d . '/config.php'; if (is_file($f)) { $v = (static function (string $f) { return include $f; })($f); if (is_array($v)) { $c = array_merge($c, array_intersect_key($v, $c)); break; } } }
    $c['studio_password'] = trim((string) $c['studio_password']); $c['studio_domain'] = strtolower(trim((string) $c['studio_domain'])); $c['site'] = rtrim((string) $c['site'], '/');
    return $c;
}
function res_docs_dir(): string { foreach (res_dirs() as $d) { if (is_file($d . '/docs/manifest.json')) return $d . '/docs'; } return ''; }
function res_manifest(): array {
    static $m = null; if ($m !== null) return $m;
    $d = res_docs_dir(); $m = $d === '' ? [] : (json_decode((string) @file_get_contents($d . '/manifest.json'), true) ?: []);
    return $m;
}

/* ---------- the records: small JSON files in the private folder, changed under one lock ---------- */
function res_file(string $name): string { return ca_storage('resources') . '/' . $name; }
function res_locked(callable $fn) {
    $h = @fopen(res_file('lock'), 'c'); if ($h) @flock($h, LOCK_EX);
    try { return $fn(); } finally { if ($h) { @flock($h, LOCK_UN); @fclose($h); } }
}
function res_get(string $name): array { $v = json_decode((string) @file_get_contents(res_file($name . '.json')), true); return is_array($v) ? $v : []; }
function res_put(string $name, array $v): void {
    $f = res_file($name . '.json'); $t = $f . '.' . bin2hex(random_bytes(4)) . '.tmp';
    if (@file_put_contents($t, json_encode($v, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES), LOCK_EX) !== false) @rename($t, $f);
}
function res_log(string $type, array $data): void {
    @file_put_contents(res_file('log-' . date('Y-m') . '.jsonl'), json_encode(['t' => time(), 'type' => $type] + $data, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) . "\n", FILE_APPEND | LOCK_EX);
}
function res_when(int $t): string { return date('H:i', $t) . ' IST, ' . date('j F Y', $t); }
function res_notify(string $subject, string $text, array $cc = []): bool { return ca_mail([res_cfg()['notify']], $subject, $text, '', $cc); }

/* ---------- sessions ---------- */
function res_token(): string { $t = (string) ($_COOKIE[RES_COOKIE] ?? ''); return preg_match('/^[a-f0-9]{64}$/', $t) ? $t : ''; }
function res_set_cookie(string $token, int $exp): void {
    // Secure on the live site (HTTPS, also when Cloudflare or a proxy ends the encryption); a plain test server on localhost is the only exception
    $secure = (($_SERVER['HTTPS'] ?? '') !== '' && $_SERVER['HTTPS'] !== 'off') || (($_SERVER['HTTP_X_FORWARDED_PROTO'] ?? '') === 'https') || strpos((string) ($_SERVER['HTTP_CF_VISITOR'] ?? ''), 'https') !== false
        || !preg_match('/^(localhost|127\.0\.0\.1)(:\d+)?$/', (string) ($_SERVER['HTTP_HOST'] ?? ''));
    setcookie(RES_COOKIE, $token, ['expires' => $exp, 'path' => '/', 'secure' => (bool) $secure, 'httponly' => true, 'samesite' => 'Lax']);
}
/* the signed-in areas of this visitor: [area => ['e' => email, 'exp' => time]]; expired ones are dropped */
function res_session(bool $touch = true): array {
    $tok = res_token(); if ($tok === '') return [];
    return res_locked(function () use ($tok, $touch) {
        $all = res_get('sessions'); $k = hash('sha256', $tok); $now = time();
        if (!isset($all[$k])) return [];
        $s = $all[$k]; $dirty = false;
        if ($now - (int) ($s['seen'] ?? 0) > RES_IDLE) { unset($all[$k]); res_put('sessions', $all); return []; }
        foreach ((array) ($s['g'] ?? []) as $g => $v) { if ((int) $v['exp'] <= $now) { unset($s['g'][$g]); $dirty = true; } }
        foreach (RES_INNER as $in => $par) {   // a restricted section stays open only while its part is open, for the same email
            if (isset($s['g'][$in]) && (!isset($s['g'][$par]) || $s['g'][$par]['e'] !== $s['g'][$in]['e'])) { unset($s['g'][$in]); $dirty = true; }
        }
        if (!$s['g']) { unset($all[$k]); res_put('sessions', $all); return []; }
        if ($touch && $now - (int) $s['seen'] > 60) { $s['seen'] = $now; $dirty = true; }
        if ($dirty) { $all[$k] = $s; res_put('sessions', $all); }
        return $s['g'];
    });
}
function res_open(string $area, string $email, int $exp, string $cid = ''): void {
    $tok = res_token(); if ($tok === '') $tok = bin2hex(random_bytes(32));
    res_locked(function () use ($tok, $area, $email, $exp, $cid) {
        $all = res_get('sessions'); $k = hash('sha256', $tok); $now = time();
        foreach ($all as $i => $s) { if ($now - (int) ($s['seen'] ?? 0) > RES_IDLE) unset($all[$i]); }
        $s = $all[$k] ?? ['g' => [], 'tix' => []];
        $s['g'][$area] = ['e' => $email, 'exp' => $exp, 'cid' => $cid]; $s['seen'] = $now; $all[$k] = $s; res_put('sessions', $all);
    });
    res_set_cookie($tok, time() + 86400);
}
const RES_PROJECT = ['pclient', 'pcons', 'pcontr', 'psupp'];   // Project Resources: its access codes, like its second keys, are valid for 7 days (17 December 2026)
function res_hours(string $g): int { return isset(RES_INNER[$g]) || in_array($g, RES_PROJECT, true) ? RES_INNER_DAYS * 24 : RES_CODE_HOURS; }
function res_span(string $g): string { return res_hours($g) === 24 ? '24 hours' : (res_hours($g) / 24) . ' days'; }
function res_need(string $area): array {
    $s = res_session(); if (!isset($s[$area])) ca_json(401, ['ok' => false, 'error' => 'Please sign in.', 'signin' => $area]);
    return $s[$area];
}

/* ---------- wrong attempts: five, then a pause of 15 minutes and a notice to the studio ---------- */
function res_paused(array $keys): bool {
    $f = res_get('fails'); $now = time();
    foreach ($keys as $k) { if (isset($f[$k]) && (int) ($f[$k]['until'] ?? 0) > $now) return true; }
    return false;
}
function res_failed(array $keys, string $area, string $email): void {
    $notice = res_locked(function () use ($keys) {
        $f = res_get('fails'); $now = time(); $tell = false;
        foreach ($f as $k => $v) { if (max((int) ($v['until'] ?? 0), (int) ($v['first'] ?? 0) + RES_PAUSE) < $now) unset($f[$k]); }
        foreach ($keys as $i => $k) {
            $v = $f[$k] ?? ['n' => 0, 'first' => $now, 'until' => 0]; $v['n']++;
            if ($v['n'] >= ($i === 0 ? RES_TRIES : RES_TRIES_IP) && $v['until'] <= $now) { $v['until'] = $now + RES_PAUSE; $v['n'] = 0; $v['first'] = $now; $tell = true; }
            $f[$k] = $v;
        }
        res_put('fails', $f); return $tell;
    });
    res_log('failed', ['area' => $area, 'email' => $email, 'paused' => $notice]);
    if ($notice) res_notify('Resources: sign-in paused after ' . RES_TRIES . ' wrong attempts', "Sign-in to " . RES_AREAS[$area] . " was paused for 15 minutes after " . RES_TRIES . " wrong attempts.\n\nEmail entered: " . $email . "\nTime: " . res_when(time()) . "\n");
}

/* ---------- access codes ---------- */
function res_new_code(): string {
    $a = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'; $s = '';
    for ($i = 0; $i < 12; $i++) $s .= $a[random_int(0, 31)];
    return substr($s, 0, 4) . '-' . substr($s, 4, 4) . '-' . substr($s, 8, 4);
}
function res_norm(string $code): string { return strtoupper(preg_replace('/[^A-Za-z0-9]/', '', $code) ?? ''); }
/* Make a code for a person, cancel any earlier one for the same email and area, send the invitation (copy to the issuer)
   and the notice to the studio. Returns the record with the readable code and what was sent. */
function res_issue(array $p, string $by, string $auto = ''): array {
    $code = res_new_code(); $now = time();
    $rec = ['id' => bin2hex(random_bytes(5)), 'g' => $p['g'], 'e' => $p['e'], 'n' => $p['n'], 'o' => $p['o'], 'p' => $p['p'], 'by' => $by, 'at' => $now, 'exp' => $now + res_hours($p['g']) * 3600,
            'h' => password_hash(res_norm($code), PASSWORD_DEFAULT), 'used' => 0, 'auto' => $auto, 'replaced' => false, 'ended' => 0, 'endby' => ''];
    res_locked(function () use ($rec, $now) {
        $all = res_get('codes');
        foreach ($all as &$c) { if ($c['e'] === $rec['e'] && $c['g'] === $rec['g'] && !$c['ended'] && $c['exp'] > $now) { $c['ended'] = $now; $c['endby'] = 'a new code'; } } unset($c);
        $all[] = $rec; res_put('codes', $all);
    });
    $cfg = res_cfg(); $area = RES_AREAS[$rec['g']]; $until = res_when($rec['exp']);
    if (isset(RES_INNER[$rec['g']])) {   // a second key: it opens the restricted section of a part, with the person's access code for that part
        $par = RES_AREAS[RES_INNER[$rec['g']]];
        $invite = "Dear " . $rec['n'] . ",\n\n" . ($auto !== '' ? "Your earlier second key expired before it was used. Here is a new one.\n\n" : '') .
            "You have been given a second key for the restricted section of " . $par . " on collaborativearchitecture.com.\n\n" .
            "1. Sign in to " . $par . " with your access code, as usual: " . $cfg['site'] . "/resources/access/#" . RES_HASH[$rec['g']] . "\n" .
            "2. At the foot of the page, in the restricted section, enter this second key.\n\nEmail: " . $rec['e'] . "\nSecond key: " . $code . "\n\n" .
            "This key is valid for 7 days, until " . $until . ". It works only together with your own access code for " . $par . ", signed in with this same email. For a new key, write to " . $cfg['notify'] . ".\n\n" .
            "The key is for your use only. Please do not forward this email.\n\nCollaborative Architecture\n";
        $subject = 'Your second key for Collaborative Architecture Resources (valid 7 days)';
    } else {
    $subject = 'Your access to Collaborative Architecture Resources (valid ' . res_span($rec['g']) . ')';
    $invite = "Dear " . $rec['n'] . ",\n\n" . ($auto !== '' ? "Your earlier access code expired before it was used. Here is a new one.\n\n" : '') .
        "You have been given access to " . $area . " on collaborativearchitecture.com.\n\n" .
        "Sign in: " . $cfg['site'] . "/resources/access/#" . RES_HASH[$rec['g']] . "\nEmail: " . $rec['e'] . "\nAccess code: " . $code . "\n\n" .
        "This code is valid for " . res_span($rec['g']) . ", until " . $until . ". After that time it will no longer work. To sign in again, choose \"Request a new authorization\" on the sign-in page or write to " . $cfg['notify'] . ". A new code is sent once the studio has authorized it.\n\n" .
        "The code is for your use only. Please do not forward this email.\n\nCollaborative Architecture\n";
    }
    $sent = ca_mail([$rec['e']], $subject, $invite, $cfg['notify'], [$by]);
    $notice = ($auto !== '' ? "Automatic replacement: the earlier code expired unused. This is the one replacement; the next code must be issued by hand.\n\n" : '') .
        "Name: " . $rec['n'] . "\nEmail: " . $rec['e'] . "\nOrganization: " . $rec['o'] . "\nProject or enquiry: " . $rec['p'] . "\nArea: " . $area . "\nIssued by: " . $by . ($auto !== '' ? ' (automatic replacement)' : '') .
        "\nIssued: " . res_when($rec['at']) . "\nExpires: " . $until . "\nAccess code: " . $code . "\nInvitation email: " . ($sent ? 'sent' : 'NOT SENT (' . (string) ($GLOBALS['ca_mail_error'] ?? 'mail error') . '). Pass the code on by hand.') . "\n";
    $told = res_notify('Access code issued: ' . $rec['n'] . ', ' . $rec['o'], $notice);
    res_log($auto !== '' ? 'replaced' : 'issued', ['id' => $rec['id'], 'area' => $rec['g'], 'email' => $rec['e'], 'by' => $by, 'invite' => $sent, 'notice' => $told]);
    return $rec + ['code' => $code, 'sent' => $sent, 'told' => $told];
}

/* ---------- housekeeping, run with ordinary requests (no scheduled job is needed; api/resources.php?a=tick does it too) ---------- */
function res_maintain(): void {
    $st = res_get('state'); $now = time();
    if ($now - (int) ($st['tick'] ?? 0) < 300) return;
    $todo = res_locked(function () use ($now) {
        $st = res_get('state'); if ($now - (int) ($st['tick'] ?? 0) < 300) return null;
        $st['tick'] = $now;
        // a code that expired without ever being used is replaced once
        $all = res_get('codes'); $repl = [];
        foreach ($all as &$c) { if (!$c['used'] && !$c['ended'] && $c['exp'] <= $now && $c['auto'] === '' && !$c['replaced'] && $now - $c['exp'] < 7 * 86400) { $c['replaced'] = true; $repl[] = $c; } } unset($c);
        if ($repl) res_put('codes', $all);
        // the weekly report: Monday 9:00 IST, for the week before (Monday to Sunday)
        $b = strtotime('monday this week 09:00'); if ($b > $now) $b = strtotime('monday last week 09:00');
        $report = null;
        if (!isset($st['report'])) $st['report'] = $b;                 // first run: the first report comes with the next Monday
        elseif ((int) $st['report'] < $b) { $st['report'] = $b; $report = $b; }
        res_put('state', $st);
        return [$repl, $report];
    });
    if (!$todo) return;
    foreach ($todo[0] as $c) res_issue(['g' => $c['g'], 'e' => $c['e'], 'n' => $c['n'], 'o' => $c['o'], 'p' => $c['p']], $c['by'], 'auto');
    if ($todo[1]) res_report($todo[1]);
    foreach (glob(res_file('log-*.jsonl')) ?: [] as $f) { if (preg_match('/log-(\d{4})-(\d{2})\.jsonl$/', $f, $m) && mktime(0, 0, 0, (int) $m[2], 1, (int) $m[1]) < strtotime('-13 months')) @unlink($f); }   // kept for 12 months
}
function res_events(int $from, int $to): array {
    $ev = [];
    foreach ([date('Y-m', $from), date('Y-m', $to)] as $ym) {
        $f = res_file('log-' . $ym . '.jsonl'); if (!is_file($f)) continue;
        foreach (file($f, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES) ?: [] as $l) { $e = json_decode($l, true); if (is_array($e) && $e['t'] >= $from && $e['t'] < $to) $ev[$e['t'] . '-' . count($ev)] = $e; }
        if (date('Y-m', $from) === date('Y-m', $to)) break;
    }
    ksort($ev); return array_values($ev);
}
function res_report(int $monday9): void {
    $to = strtotime('today 00:00', $monday9); $from = $to - 7 * 86400; $ev = res_events($from, $to); $m = res_manifest();
    $by = []; foreach ($ev as $e) $by[$e['type']][] = $e;
    $t = "Resources: weekly report\nWeek: Monday " . date('j F Y', $from) . " to Sunday " . date('j F Y', $to - 86400) . " (times in IST)\n\nDOWNLOADS\n";
    $dl = []; foreach ($by['download'] ?? [] as $e) $dl[$e['doc']][] = $e;
    if (!$dl) $t .= "No downloads this week.\n";
    foreach ($dl as $d => $list) { $t .= "\n" . ($m[$d]['title'] ?? $d) . ": " . count($list) . "\n"; foreach ($list as $e) $t .= "  " . date('D j M, H:i', $e['t']) . "  " . $e['email'] . "  (" . RES_AREAS[$e['area']] . ")\n"; }
    $line = function (string $h, array $list, callable $f) use (&$t) { $t .= "\n" . $h . ": " . count($list) . "\n"; foreach ($list as $e) $t .= "  " . date('D j M, H:i', $e['t']) . "  " . $f($e) . "\n"; };
    $line('SIGN-INS', $by['signin'] ?? [], fn($e) => $e['email'] . '  (' . RES_AREAS[$e['area']] . ')');
    $line('CODES ISSUED', $by['issued'] ?? [], fn($e) => $e['email'] . '  (' . RES_AREAS[$e['area']] . '), by ' . $e['by']);
    $line('AUTOMATIC REPLACEMENTS', $by['replaced'] ?? [], fn($e) => $e['email'] . '  (' . RES_AREAS[$e['area']] . ')');
    $line('FAILED ATTEMPTS', $by['failed'] ?? [], fn($e) => $e['email'] . '  (' . RES_AREAS[$e['area']] . ')' . (!empty($e['paused']) ? '  PAUSED' : ''));
    res_notify('Resources: weekly report, ' . date('j M', $from) . ' to ' . date('j M Y', $to - 86400), $t);
}

/* ---------- requests ---------- */
header('X-Robots-Tag: noindex, nofollow');
$a = (string) ($_GET['a'] ?? '');
$post = ['signin', 'signout', 'issue', 'ticket'];
if (in_array($a, $post, true)) ca_guard();
elseif (($_SERVER['REQUEST_METHOD'] ?? '') !== 'GET') ca_json(405, ['ok' => false, 'error' => 'Not accepted.']);
res_maintain();
$cfg = res_cfg(); $ip = hash('sha256', 'ip|' . ca_client_ip());

if ($a === 'tick') ca_json(200, ['ok' => true]);

/* the host's check after an upload: says only whether each part is in place, never a value */
if ($a === 'check') {
    $dir = ca_storage('resources'); $probe = $dir . '/.probe'; $w = @file_put_contents($probe, '1') !== false; @unlink($probe);
    $man = res_manifest(); $files = 0; foreach ($man as $id => $d) { if (is_file(res_docs_dir() . '/' . $id . '/file.pdf')) $files++; }
    ca_json(200, ['ok' => $w && $files === count($man) && $files > 0, 'php' => PHP_VERSION, 'private_folder_writable' => $w, 'documents_listed' => count($man), 'documents_found' => $files,
        'studio_password_set' => $cfg['studio_password'] !== '', 'mail_account_configured' => (bool) ca_google_account((string) $cfg['notify']) || !empty(ca_config()['smtp']['host'])]);
}

if ($a === 'state') {
    $out = []; foreach (res_session() as $g => $v) $out[$g] = ['e' => $v['e'], 'until' => $v['exp'] * 1000];
    $docs = []; foreach (res_manifest() as $id => $d) { if (array_intersect(array_keys($out), (array) $d['areas'])) $docs[$id] = ['pages' => (int) $d['pages'], 'areas' => $d['areas'], 'title' => (string) $d['title'], 'code' => (string) ($d['code'] ?? ''), 'wide' => !empty($d['wide'])]
        + (isset($d['skip']) ? ['skip' => array_map('intval', (array) $d['skip'])] : []) + (isset($d['links']) ? ['links' => (object) $d['links']] : []); }   // only what this visitor's areas hold
    ca_json(200, ['ok' => true, 'areas' => (object) $out, 'docs' => (object) $docs, 'now' => time() * 1000]);
}

if ($a === 'signin') {
    $g = ca_field('g', 10); $e = strtolower(ca_line(ca_field('e', 200))); $c = ca_field('c', 200);
    if (!isset(RES_AREAS[$g])) ca_json(400, ['ok' => false, 'error' => 'Not accepted.']);
    $bad = $g === 'studio' ? 'The email or password is not right.' : (isset(RES_INNER[$g]) ? 'The second key is not right, or it has expired.' : 'The email or access code is not right, or the code has expired.');
    if (!filter_var($e, FILTER_VALIDATE_EMAIL) || $c === '') ca_json(422, ['ok' => false, 'error' => $g === 'studio' ? 'Enter your studio email and the studio password.' : 'Enter your registered email and your access code.']);
    $keys = [hash('sha256', $g . '|' . $e), $ip];
    if (res_paused($keys)) ca_json(429, ['ok' => false, 'error' => 'Sign-in is paused for 15 minutes after several wrong attempts. Please try again later.']);
    if (isset(RES_INNER[$g])) {   // a second key opens nothing on its own: the part must be open, with the same email
        $par = RES_INNER[$g]; $open = res_session();
        if (!isset($open[$par])) ca_json(401, ['ok' => false, 'error' => 'Sign in to ' . RES_AREAS[$par] . ' first, then enter the second key.', 'signin' => $par]);
        if ($open[$par]['e'] !== $e) ca_json(403, ['ok' => false, 'error' => 'The second key works only with the email you signed in with to ' . RES_AREAS[$par] . '.']);
    }
    if ($g === 'studio') {
        if (substr($e, -strlen('@' . $cfg['studio_domain'])) !== '@' . $cfg['studio_domain']) ca_json(403, ['ok' => false, 'error' => 'Studio Resources is open to ' . $cfg['studio_domain'] . ' email addresses only.']);
        if ($cfg['studio_password'] === '') ca_json(503, ['ok' => false, 'error' => 'The Studio sign-in is not set up yet.']);
        if (!hash_equals($cfg['studio_password'], $c)) { res_failed($keys, $g, $e); ca_json(401, ['ok' => false, 'error' => $bad]); }
        $exp = time() + RES_STUDIO_HOURS * 3600; res_open('studio', $e, $exp); res_log('signin', ['area' => 'studio', 'email' => $e]);
        ca_json(200, ['ok' => true, 'area' => ['e' => $e, 'until' => $exp * 1000]]);
    }
    $hit = res_locked(function () use ($g, $e, $c) {
        $all = res_get('codes'); $now = time(); $n = res_norm($c);
        foreach ($all as $i => $r) {
            if ($r['g'] !== $g || $r['e'] !== $e || $r['ended'] || $r['exp'] <= $now) continue;
            if (password_verify($n, $r['h'])) { if (!$r['used']) { $all[$i]['used'] = $now; res_put('codes', $all); } return $all[$i]; }
        }
        return null;
    });
    if (!$hit) { res_failed($keys, $g, $e); ca_json(401, ['ok' => false, 'error' => $bad]); }
    res_open($g, $e, (int) $hit['exp'], $hit['id']); res_log('signin', ['area' => $g, 'email' => $e]);
    res_notify('Resources sign-in: ' . $e . ', ' . RES_AREAS[$g], "A person signed in to the restricted area.\n\nEmail: " . $e . "\nName: " . $hit['n'] . ", " . $hit['o'] . "\nArea: " . RES_AREAS[$g] . "\nTime: " . res_when(time()) . "\nAccess ends: " . res_when((int) $hit['exp']) . "\n");
    ca_json(200, ['ok' => true, 'area' => ['e' => $e, 'until' => $hit['exp'] * 1000]]);
}

if ($a === 'signout') {
    $g = ca_field('g', 10); $tok = res_token();
    if ($tok !== '') res_locked(function () use ($tok, $g) { $all = res_get('sessions'); $k = hash('sha256', $tok); if (isset($all[$k])) { if ($g === '' || $g === 'all') unset($all[$k]); else { unset($all[$k]['g'][$g]); if (!$all[$k]['g']) unset($all[$k]); } res_put('sessions', $all); } });
    ca_json(200, ['ok' => true]);
}

if ($a === 'issue') {
    $me = res_need('studio');
    $p = ['n' => ca_line(ca_field('n', 120)), 'e' => strtolower(ca_line(ca_field('m', 200))), 'o' => ca_line(ca_field('o', 160)), 'p' => ca_line(ca_field('p', 200)), 'g' => ca_field('area', 10)];
    if ($p['n'] === '' || $p['o'] === '' || $p['p'] === '') ca_json(422, ['ok' => false, 'error' => 'Enter the person’s name, organization and the project or enquiry.']);
    if (!filter_var($p['e'], FILTER_VALIDATE_EMAIL)) ca_json(422, ['ok' => false, 'error' => 'Enter the person’s work email.']);
    if (preg_match('/^(info|office|admin|contact|hello|mail|sales|enquiry|enquiries|support|team)@/', $p['e'])) ca_json(422, ['ok' => false, 'error' => 'Codes are issued to named individuals only, not to shared mailboxes such as info@ or office@.']);
    if (!in_array($p['g'], RES_ISSUE, true)) ca_json(422, ['ok' => false, 'error' => 'Choose the area this person may enter.']);
    if (ca_field('k', 5) !== '1') ca_json(422, ['ok' => false, 'error' => 'Confirm that you have checked the person and their email.']);
    $r = res_issue($p, $me['e']);
    ca_json(200, ['ok' => true, 'code' => $r['code'], 'until' => $r['exp'] * 1000, 'at' => $r['at'] * 1000, 'sent' => $r['sent'], 'told' => $r['told'], 'by' => $me['e'], 'notify' => $cfg['notify']]);
}

/* documents: a sheet as a picture, or the file itself through a short-lived link */
$doc = function (string $id, string $g): array {
    $m = res_manifest(); if (!preg_match('/^[a-z0-9-]{1,40}$/', $id) || !isset($m[$id]) || !in_array($g, (array) $m[$id]['areas'], true)) ca_json(404, ['ok' => false, 'error' => 'Not found.']);
    return $m[$id];
};
if ($a === 'page') {
    $g = (string) ($_GET['g'] ?? ''); $id = (string) ($_GET['d'] ?? ''); $n = (int) ($_GET['p'] ?? 0);
    if (!isset(RES_AREAS[$g])) ca_json(404, ['ok' => false, 'error' => 'Not found.']);
    res_need($g); $d = $doc($id, $g);
    $f = res_docs_dir() . '/' . basename($id) . '/p-' . sprintf('%02d', $n) . '.jpg';
    if ($n < 1 || $n > (int) $d['pages'] || !is_file($f)) ca_json(404, ['ok' => false, 'error' => 'Not found.']);
    header('Content-Type: image/jpeg'); header('Content-Length: ' . filesize($f)); header('Cache-Control: private, max-age=900'); header('X-Content-Type-Options: nosniff');
    readfile($f); exit;
}
if ($a === 'ticket') {
    $g = ca_field('g', 10); $id = ca_field('d', 40);
    if (!isset(RES_AREAS[$g])) ca_json(404, ['ok' => false, 'error' => 'Not found.']);
    res_need($g); $d = $doc($id, $g); if (empty($d['file'])) ca_json(404, ['ok' => false, 'error' => 'This document has no download.']);
    $t = bin2hex(random_bytes(20)); $tok = res_token();
    res_locked(function () use ($tok, $t, $id, $g) { $all = res_get('sessions'); $k = hash('sha256', $tok); if (!isset($all[$k])) return; $now = time();
        $tix = array_filter((array) ($all[$k]['tix'] ?? []), fn($x) => $x['exp'] > $now); $tix[$t] = ['d' => $id, 'g' => $g, 'exp' => $now + RES_TICKET, 'n' => 0]; $all[$k]['tix'] = $tix; res_put('sessions', $all); });
    ca_json(200, ['ok' => true, 'url' => '/api/resources.php?a=dl&t=' . $t]);
}
if ($a === 'dl') {
    $t = (string) ($_GET['t'] ?? ''); $tok = res_token(); $s = res_session();
    $x = ($tok === '' || !preg_match('/^[a-f0-9]{40}$/', $t)) ? null : res_locked(function () use ($tok, $t) { $all = res_get('sessions'); $k = hash('sha256', $tok); $x = $all[$k]['tix'][$t] ?? null;
        if (!$x || $x['exp'] <= time() || $x['n'] >= RES_FETCHES) return null; $all[$k]['tix'][$t]['n']++; res_put('sessions', $all); return $x; });
    if (!$x || !isset($s[$x['g']])) { http_response_code(403); header('Content-Type: text/plain; charset=utf-8'); echo 'This download link has expired. Please go back to the page and choose Download again.'; exit; }
    $d = $doc($x['d'], $x['g']); $f = res_docs_dir() . '/' . basename($x['d']) . '/' . basename((string) $d['file']);
    if (!is_file($f) || !hash_equals((string) $d['sha256'], hash_file('sha256', $f))) {   // the file is not the one that was published: nothing is sent
        res_log('blocked', ['doc' => $x['d'], 'email' => $s[$x['g']]['e'], 'area' => $x['g']]);
        res_notify('Resources: a download was blocked', "The file of \"" . $d['title'] . "\" on the server does not match its recorded fingerprint, so the download was blocked.\n\nAsked by: " . $s[$x['g']]['e'] . "\nTime: " . res_when(time()) . "\n\nPlease tell the host and have the file checked and published again.\n");
        http_response_code(503); header('Content-Type: text/plain; charset=utf-8'); echo 'This document is not available at the moment. The studio has been told.'; exit;
    }
    if ($x['n'] === 0) res_log('download', ['doc' => $x['d'], 'email' => $s[$x['g']]['e'], 'area' => $x['g']]);
    while (ob_get_level()) ob_end_clean();
    header('Content-Type: ' . ($d['type'] ?? 'application/pdf')); header('Content-Length: ' . filesize($f)); header('Content-Disposition: attachment; filename="' . preg_replace('/[^A-Za-z0-9._-]/', '-', (string) $d['name']) . '"');
    header('Cache-Control: private, no-store'); header('X-Content-Type-Options: nosniff');
    readfile($f); exit;
}
ca_json(404, ['ok' => false, 'error' => 'Not found.']);
