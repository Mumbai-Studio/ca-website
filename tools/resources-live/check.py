#!/usr/bin/env python3
"""Checks for the resources1 package, in a local copy of the site's server rules (same Content-Security-Policy, same folder lookup).
  check.py serve <out dir> <site public dir>                 serve on :8770 (package first, then the site's own files)
  check.py used  <out dir>                                   which stylesheet selectors the two pages use -> work/used.json
  check.py test  <out dir>                                   the checks; writes work/report.json, the share picture and screenshots"""
import sys, os, json, re, asyncio, http.server, mimetypes
CSP = ("default-src 'self'; script-src 'self' 'sha256-so78EsL13WkSv15ejZupKLYhNIGDM9+A9L5nirao6W4=' 'sha256-82AwgoR/TRkX92d7lf5f4CyUZ9Hw039ex9zYKrVMk7M=' https://www.googletagmanager.com https://challenges.cloudflare.com; "
       "style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self' data: blob: https://www.google-analytics.com https://www.googletagmanager.com; media-src 'self' blob:; "
       "connect-src 'self' https://*.google-analytics.com https://*.analytics.google.com https://www.googletagmanager.com https://challenges.cloudflare.com; frame-src https://challenges.cloudflare.com; "
       "frame-ancestors 'self'; base-uri 'self'; form-action 'self'; object-src 'none'")
PAGES = ['/resources/', '/resources/collaborative-methods/']; BASE = 'http://localhost:8770'
mode, out = sys.argv[1:3]
if mode == 'serve':
    roots = [os.path.join(out, 'upload'), sys.argv[3]]; mimetypes.add_type('image/webp', '.webp'); mimetypes.add_type('text/markdown', '.md'); mimetypes.add_type('font/woff2', '.woff2')
    class H(http.server.BaseHTTPRequestHandler):
        def log_message(s, *a): pass
        def do_GET(s):
            p = s.path.split('?')[0].split('#')[0]
            for r in roots:
                for c in (p, p.rstrip('/') + '/index.html'):
                    f = os.path.normpath(os.path.join(r, c.lstrip('/')))
                    if f.startswith(r) and os.path.isfile(f):
                        b = open(f, 'rb').read(); s.send_response(200); s.send_header('Content-Type', (mimetypes.guess_type(f)[0] or 'application/octet-stream') + ('; charset=utf-8' if f.endswith(('.html', '.css', '.js', '.md')) else ''))
                        s.send_header('Content-Length', str(len(b))); s.send_header('Content-Security-Policy', CSP); s.send_header('X-Content-Type-Options', 'nosniff'); s.end_headers(); s.wfile.write(b); return
            s.send_response(404); s.send_header('Content-Type', 'text/plain'); s.end_headers(); s.wfile.write(b'404')
    http.server.ThreadingHTTPServer(('127.0.0.1', 8770), H).serve_forever()

from playwright.async_api import async_playwright
CHROME = '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'
VIEWS = [('desktop', dict(viewport={'width': 1440, 'height': 900})), ('laptop', dict(viewport={'width': 1280, 'height': 720})), ('tablet', dict(viewport={'width': 820, 'height': 1180}, has_touch=True, is_mobile=True)),
         ('phone', dict(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, device_scale_factor=2))]
async def used():
    probe = json.load(open(os.path.join(out, 'work', 'probe.json'), encoding='utf-8')); hit = {k: False for k in probe}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME)
        for path in PAGES:
            pg = await b.new_page(); await pg.goto(BASE + path); await pg.wait_for_timeout(500)
            r = await pg.evaluate("(pr)=>{const o={};for(const k in pr){const s=pr[k];if(!s||/[>+~]$/.test(s)){o[k]=true;continue}try{o[k]=!!document.querySelector(s)}catch(e){o[k]=true}}return o}", probe)
            for k, v in r.items(): hit[k] = hit[k] or v
        await b.close()
    json.dump(hit, open(os.path.join(out, 'work', 'used.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('selectors', len(hit), 'used', sum(hit.values()))
async def test():
    rep = {}; shots = os.path.join(out, 'work', 'shots'); os.makedirs(shots, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME)
        for name, kw in VIEWS:
            for path in PAGES:
                cx = await b.new_context(**kw); pg = await cx.new_page(); errs = []; reqs = []
                pg.on('pageerror', lambda e: errs.append('error: ' + str(e))); pg.on('console', lambda m: errs.append(m.type + ': ' + m.text) if m.type in ('error', 'warning') else None)
                pg.on('response', lambda r: reqs.append((r.status, r.url.replace(BASE, ''), int(r.headers.get('content-length', 0)))))
                await pg.add_init_script("window.__cls=0;window.__lcp=0;new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.__cls+=e.value}).observe({type:'layout-shift',buffered:true});new PerformanceObserver(l=>{for(const e of l.getEntries())window.__lcp=e.startTime}).observe({type:'largest-contentful-paint',buffered:true});")
                await pg.goto(BASE + path, wait_until='load'); await pg.wait_for_timeout(1200)
                first = [r for r in reqs]; cls_load = await pg.evaluate('+window.__cls.toFixed(4)')
                h = await pg.evaluate('document.documentElement.scrollHeight')
                for y in range(0, h, 500): await pg.evaluate('y=>window.scrollTo(0,y)', y); await pg.wait_for_timeout(120)
                await pg.evaluate('window.scrollTo(0,0)'); await pg.wait_for_timeout(500)
                m = await pg.evaluate("""()=>({overflow:document.documentElement.scrollWidth-innerWidth,cls:+window.__cls.toFixed(4),lcp:Math.round(window.__lcp),h1:document.querySelectorAll('h1').length,title:document.title,
                    imgs:[...document.images].filter(i=>!i.complete||!i.naturalWidth).map(i=>i.getAttribute('src')),noalt:[...document.images].filter(i=>!i.hasAttribute('alt')).length,
                    links:[...new Set([...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href')))],ring:document.querySelector('.cm-anim [data-ring="1"]')?document.querySelector('.cm-anim [data-ring="1"]').getAttribute('transform'):null,
                    hdr:document.getElementById('hdr').className})""")
                m['cls_load'] = cls_load; m['errors'] = errs; m['bad'] = [r for r in reqs if r[0] >= 400]; m['first_load_requests'] = len(first); m['first_load_bytes'] = sum(r[2] for r in first); m['all_bytes'] = sum(r[2] for r in reqs)
                rep[name + ' ' + path] = m
                await pg.screenshot(path=os.path.join(shots, f'{name}-{path.strip("/").replace("/", "_")}.png'))
                if name == 'desktop' and 'methods' in path:   # menu, and the share picture from the cover
                    await pg.click('#menu-open'); await pg.wait_for_timeout(700); m['menu_open'] = await pg.evaluate('!document.getElementById("menu").hidden'); await pg.screenshot(path=os.path.join(shots, 'menu.png'))
                    await pg.keyboard.press('Escape'); await pg.wait_for_timeout(700); m['menu_closed'] = await pg.evaluate('document.getElementById("menu").hidden')
                await cx.close()
        # no script: the text must all be in the page
        cx = await b.new_context(java_script_enabled=False); pg = await cx.new_page(); await pg.goto(BASE + PAGES[1]); t = await pg.inner_text('body')
        rep['no script'] = {k: (k in t) for k in ['COLLABORATIVE METHODS', 'INNOVATIVE', 'RESPONSIVE', 'PERFORMATIVE', 'COLLABORATIVE', 'evidence-based brief', 'PRIVATE COMMISSIONS', 'DESIGN BEYOND THE BRIEF']}; await cx.close()
        # share picture: the cover, still
        cx = await b.new_context(viewport={'width': 1200, 'height': 630}, java_script_enabled=False); pg = await cx.new_page(); await pg.goto(BASE + PAGES[1]); await pg.wait_for_timeout(600)
        await pg.screenshot(path=os.path.join(out, 'work', 'share.png')); await cx.close(); await b.close()
    json.dump(rep, open(os.path.join(out, 'work', 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k, m in rep.items():
        if k == 'no script': print(k, m); continue
        print(f"{k:48s} errors {len(m['errors'])} bad {len(m['bad'])} overflow {m['overflow']} CLS at load {m['cls_load']}, with scrolling {m['cls']} LCP {m['lcp']}ms h1 {m['h1']} broken imgs {len(m['imgs'])} first load {m['first_load_requests']} req {m['first_load_bytes']//1024} KB, all {m['all_bytes']//1024} KB")
        for e in m['errors'] + [str(x) for x in m['bad']]: print('    ', e[:200])
asyncio.run(used() if mode == 'used' else test())
