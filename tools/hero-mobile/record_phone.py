import asyncio, os, sys, mimetypes, re, json
from playwright.async_api import async_playwright
SITE = 'https://collaborativearchitecture.com'
CHROME = '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'
INIT = r"""
(() => {
  let a = 7 >>> 0; const prng = () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  Math.random = function () { const s = (new Error().stack || ''); if (s.includes('caPick')) return window.__capR; return prng(); };
  try { localStorage.setItem('ca-cookies', 'essential'); localStorage.setItem('ca-cookies-t', String(Date.now())); } catch (e) {}
  document.cookie = 'ca-agent=1; path=/';
})();
"""
SIZES = None
def phone_crop(root, stem, k):
    """stand-in for the site's phone crop files: the same 3:4 crop the size list names, taken at k% across"""
    global SIZES
    from PIL import Image
    if SIZES is None:
        t = open(os.path.join(root, 'assets', [x for x in os.listdir(os.path.join(root, 'assets')) if x.startswith('sizes.')][-1])).read()
        SIZES = json.loads(t[t.index('{'):t.rindex('}') + 1])
    src = os.path.join(root, stem + '.webp'); out = os.path.join('/home/claude/homerev/crops', stem + '-m%d.webp' % k)
    if os.path.isfile(out): return out
    if not os.path.isfile(src): return None
    im = Image.open(src); W, H = im.size; info = SIZES.get(stem + '.webp')
    w = round(info[3][str(k)] * W / info[0]) if info and str(k) in info[3] else round(H * .75)
    w = min(w, W); x = round((W - w) * k / 100)
    os.makedirs(os.path.dirname(out), exist_ok=True); im.crop((x, 0, x + w, H)).save(out, 'WEBP', quality=88); return out
def handler(root):
    async def h(route):
        u = route.request.url
        if not u.startswith(SITE): return await route.fulfill(status=204, body='')
        p = u[len(SITE):].split('?')[0].split('#')[0]
        f = os.path.join(root, p.lstrip('/'))
        if os.path.isdir(f): f = os.path.join(f, 'index.html')
        if not os.path.isfile(f) and os.path.isfile(f + '/index.html'): f += '/index.html'
        if not os.path.isfile(f):
            m = re.match(r'(.*)-m(\d+)\.webp$', p.lstrip('/'))
            if m: f = phone_crop(root, m.group(1), int(m.group(2)))
        if not f or not os.path.isfile(f): print('404', u); return await route.fulfill(status=404, body='')
        ct = mimetypes.guess_type(f)[0] or 'application/octet-stream'
        if f.endswith('.js'): ct = 'text/javascript'
        if f.endswith('.webp'): ct = 'image/webp'
        data = open(f, 'rb').read()
        rng = route.request.headers.get('range')
        if rng and f.endswith('.mp4'):
            m = re.match(r'bytes=(\d+)-(\d*)', rng); s = int(m.group(1)); e = int(m.group(2)) if m.group(2) else len(data) - 1
            return await route.fulfill(status=206, body=data[s:e+1], headers={'Content-Type': ct, 'Content-Range': f'bytes {s}-{e}/{len(data)}', 'Accept-Ranges': 'bytes'})
        return await route.fulfill(status=200, body=data, headers={'Content-Type': ct, 'Accept-Ranges': 'bytes'})
    return h
async def run(root, capR, outdir, secs, shots, video=True, w=390, h=844):
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path=CHROME, args=['--autoplay-policy=no-user-gesture-required'])
        kw = dict(viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=True, has_touch=True,
                  user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1')
        if video: kw['record_video_dir'] = outdir; kw['record_video_size'] = {'width': w * 2, 'height': h * 2}
        cx = await b.new_context(**kw)
        await cx.add_init_script(INIT.replace('window.__capR', str(capR)))
        await cx.route('**/*', handler(root))
        p = await cx.new_page(); log = []
        p.on('console', lambda m: log.append(m.type + ': ' + m.text))
        p.on('pageerror', lambda e: log.append('pageerror: ' + str(e)))
        await p.goto(SITE + '/')
        import time; T0 = time.monotonic(); marks = []
        for i in range(int(secs * 4)):
            await p.wait_for_timeout(250)
            if time.monotonic() - T0 > secs: break
            st = await p.evaluate("(() => { const h = document.querySelector('.hero'); const on = [...document.querySelectorAll('.hero .bg')].findIndex(b => b.classList.contains('on')); return h ? h.className + ' | bg' + on + ' | ' + (document.querySelector('.hero .reel span')||{}).textContent : 'none'; })()")
            if not marks or marks[-1][1] != st: marks.append((round(time.monotonic() - T0, 2), st))
            if (i / 4) in shots: await p.screenshot(path=os.path.join(outdir, f'shot-{i/4:05.2f}.png'))
        cap = await p.evaluate("document.querySelector('.hero h1') && document.querySelector('.hero h1').innerText")
        vp = p.video; await cx.close(); await b.close()
        if vp: os.replace(await vp.path(), os.path.join(outdir, 'video.webm'))
        return marks, log, cap
if __name__ == '__main__':
    root, capR, outdir, secs = sys.argv[1], float(sys.argv[2]), sys.argv[3], float(sys.argv[4])
    shots = [float(x) for x in sys.argv[5].split(',')] if len(sys.argv) > 5 and sys.argv[5] else []
    video = (sys.argv[6] != 'novideo') if len(sys.argv) > 6 else True
    os.makedirs(outdir, exist_ok=True)
    marks, log, cap = asyncio.run(run(root, capR, outdir, secs, shots, video))
    print('caption:', repr(cap)); [print(m) for m in marks]; print('\n'.join(log[:15]))
