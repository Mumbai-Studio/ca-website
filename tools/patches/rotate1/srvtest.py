#!/usr/bin/env python3
"""Patch rotate1: the Design Snippet's quarterly rule, tried on Apache and nginx with the server's clock set to a list of dates
(faketime). For each date: the page and the PDF at their own addresses are the quarter's set, the sets folder is closed, and the
cache header is right. Usage: srvtest.py <site folder with the new .htaccess> <new nginx.conf> <rotate1.json>"""
import sys, os, re, json, subprocess, time, http.client, tempfile, shutil, hashlib
www, ngconf, order = os.path.abspath(sys.argv[1]), sys.argv[2], json.load(open(sys.argv[3]))['order']
MODS = '/usr/lib/apache2/modules'
def req(port, path):
    c = http.client.HTTPConnection('127.0.0.1', port, timeout=10)
    c.request('GET', path, headers={'Host': 'collaborativearchitecture.com', 'X-Forwarded-Proto': 'https', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36'})
    r = c.getresponse(); b = r.read(); h = {k.lower(): v for k, v in r.getheaders()}; c.close(); return r.status, h, b
def wait(port):
    for _ in range(60):
        try: req(port, '/version.txt'); return
        except OSError: time.sleep(.25)
    raise SystemExit('server did not start')
LIB = '/usr/lib/x86_64-linux-gnu/faketime/libfaketime.so.1'
fake = lambda day: dict(os.environ, LD_PRELOAD=LIB, FAKETIME='@' + day + ' 12:00:00', FAKETIME_DONT_RESET='1')   # the server itself runs with this clock
def apache(day, port, tmp):
    conf = os.path.join(tmp, 'a.conf')
    open(conf, 'w').write(f'''ServerRoot "{tmp}"\nPidFile "{tmp}/a.pid"\nListen 127.0.0.1:{port}\nServerName localhost\nErrorLog "{tmp}/a.err"\n
LoadModule mpm_prefork_module {MODS}/mod_mpm_prefork.so\nLoadModule authz_core_module {MODS}/mod_authz_core.so\nLoadModule dir_module {MODS}/mod_dir.so\nLoadModule mime_module {MODS}/mod_mime.so
LoadModule rewrite_module {MODS}/mod_rewrite.so\nLoadModule headers_module {MODS}/mod_headers.so\nLoadModule deflate_module {MODS}/mod_deflate.so\nLoadModule filter_module {MODS}/mod_filter.so\nLoadModule env_module {MODS}/mod_env.so
TypesConfig /etc/mime.types\nDocumentRoot "{www}"\n<Directory "{www}">\n AllowOverride All\n Require all granted\n</Directory>\n''')
    return subprocess.Popen(['apache2', '-X', '-f', conf], env=fake(day), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def nginx(day, port, tmp):
    t = open(ngconf, encoding='utf-8').read()
    http_part, servers = t[:t.index('\nserver {')], t[t.index('\nserver {'):]
    main = servers[servers.rindex('\nserver {'):]                      # the https server of the real domain, here on a local port
    main = re.sub(r'listen 443 ssl; listen \[::\]:443 ssl; http2 on;', f'listen 127.0.0.1:{port};', main)
    main = main.replace('root /var/www/collaborativearchitecture.com;', f'root {www};')
    main = main.replace('include fastcgi_params;', '')
    conf = os.path.join(tmp, 'n.conf')
    open(conf, 'w').write(f'daemon off; master_process off; pid {tmp}/n.pid; error_log {tmp}/n.err;\nevents {{}}\nhttp {{\naccess_log off; client_body_temp_path {tmp}/b; proxy_temp_path {tmp}/p; fastcgi_temp_path {tmp}/f; uwsgi_temp_path {tmp}/u; scgi_temp_path {tmp}/s;\n' + http_part + main + '\n}\n')
    chk = subprocess.run(['nginx', '-t', '-c', conf], capture_output=True, text=True); assert chk.returncode == 0, chk.stderr
    return subprocess.Popen(['nginx', '-c', conf], env=fake(day), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
sha = lambda b: hashlib.sha256(b).hexdigest()
ds = os.path.join(www, 'design-snippet')
FILES = {1: ('index.html', 'Collaborative-Architecture-Design-Snippet.pdf')}
for s in (2, 3, 4): FILES[s] = (f'sets/set-{s:02d}.html', f'sets/Collaborative-Architecture-Design-Snippet-Set-{s:02d}.pdf')
want = {s: tuple(sha(open(os.path.join(ds, f), 'rb').read()) for f in FILES[s]) for s in FILES}
def set_for(day):
    y, m, _ = map(int, day.split('-')); return order.get(f'{y}Q{(m - 1) // 3 + 1}', 1)
DAYS = ['2026-11-30', '2026-12-31', '2027-01-01', '2027-03-31', '2027-04-01', '2027-06-30', '2027-07-01', '2027-10-01', '2028-01-01', '2029-02-15', '2030-05-05',
        '2031-08-20', '2032-11-11', '2033-01-01', '2034-07-07', '2035-12-31', '2036-01-01', '2036-04-01', '2036-10-01', '2036-12-31', '2037-01-01', '2040-06-01']
PDF = '/design-snippet/Collaborative-Architecture-Design-Snippet.pdf'
bad = 0; seen = set()
for name, start, port, closed, pdftype in (('Apache', apache, 8171, 410, 'application/pdf'), ('nginx', nginx, 8172, 404, 'application/pdf')):
    for day in DAYS:
        tmp = tempfile.mkdtemp(); p = start(day, port, tmp)
        try:
            wait(port); s = set_for(day); seen.add(s); rows = []
            for path in ('/design-snippet/', '/design-snippet/index.html', '/design-snippet/?from=studio'):
                st, h, b = req(port, path)
                rows.append((path, st == 200 and sha(b) == want[s][0] and f'Set {s:02d}</span>'.encode() in b and h.get('content-type', '').startswith('text/html') and 'max-age=0' in h.get('cache-control', ''), st))
            st, h, b = req(port, PDF)
            rows.append((PDF, st == 200 and sha(b) == want[s][1] and h.get('content-type', '') == pdftype and h.get('cache-control', '') == 'public, max-age=0, must-revalidate', (st, h.get('cache-control'))))
            for path in ('/design-snippet/sets/', '/design-snippet/sets/set-02.html', '/design-snippet/sets/set-03.html', '/design-snippet/sets/set-04.html', '/design-snippet/%73ets/set-02.html',
                         '/design-snippet/sets/Collaborative-Architecture-Design-Snippet-Set-03.pdf', '/design-snippet//sets/set-04.html', '/design-snippet/sets/set-02.html?x=/design-snippet/ '.replace(' ', '%20')):
                st, h, b = req(port, path); rows.append((path, st == closed and b'Set 0' not in b and not b.startswith(b'%PDF'), st))
            st, h, b = req(port, '/design-snippet')   # without the slash: Apache sends the visitor to the address with it; nginx shows the page, as it does today
            rows.append(('/design-snippet', st == 301 and h.get('location', '').endswith('/design-snippet/') if name == 'Apache' else st == 200 and sha(b) == want[s][0], (st, h.get('location'))))
            for path, ok_code in (('/', 200), ('/studio/', 200), ('/version.txt', 200), ('/llms.txt', 200), ('/no-such-page/', 404)):
                st, h, b = req(port, path); rows.append((path, st == ok_code, st))
            fails = [r for r in rows if not r[1]]; bad += len(fails)
            print(f'{name:6} {day}  set {s}  {len(rows) - len(fails)}/{len(rows)} ok', *[f'\n      FAIL {r[0]} {r[2]}' for r in fails])
        finally:
            p.terminate(); p.wait(); shutil.rmtree(tmp, ignore_errors=True)
            for _ in range(40):   # the port is free again before the next date starts
                try: req(port, '/version.txt'); time.sleep(.1)
                except OSError: break
            else: raise SystemExit('the server of the last date is still running')
assert seen == {1, 2, 3, 4}
print('ALL OK' if not bad else f'{bad} FAILED'); sys.exit(1 if bad else 0)
