import asyncio, sys, os, json, statistics
sys.path.insert(0, os.path.dirname(__file__))
from run import handler, INIT, SITE, CHROME
from playwright.async_api import async_playwright
LOG = r"""
(() => { window.__f = []; window.__c = []; const t0 = performance.now();
  const loop = t => { window.__f.push(t); requestAnimationFrame(loop); }; requestAnimationFrame(loop);
  let last = ''; const rec = () => { const h = document.querySelector('.hero'); if (!h) return; const bg = [...h.querySelectorAll('.bg')].findIndex(b => b.classList.contains('on')); const s = h.className + ' bg' + bg; if (s !== last) { last = s; window.__c.push([performance.now(), s]); } };
  const go = () => new MutationObserver(rec).observe(document.documentElement, { attributes: true, subtree: true, attributeFilter: ['class'] });
  if (document.documentElement) go(); else document.addEventListener('DOMContentLoaded', go); })();
"""
async def one(root, cpu, secs, cap):
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path=CHROME, args=['--autoplay-policy=no-user-gesture-required'])
        cx = await b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
        await cx.add_init_script(INIT.replace('window.__capR', str(cap))); await cx.add_init_script(LOG); await cx.route('**/*', handler(root))
        p = await cx.new_page(); cdp = await cx.new_cdp_session(p)
        if cpu > 1: await cdp.send('Emulation.setCPUThrottlingRate', {'rate': cpu})
        await p.goto(SITE + '/'); await p.wait_for_timeout(secs * 1000)
        f = await p.evaluate('window.__f'); c = await p.evaluate('window.__c'); await b.close(); print('frames', len(f), 'changes', len(c)); return f, c
def windows(f, c):
    ev = []; prev = ''
    for t, s in c:
        k = None
        if 'settled' in s and 'settled' not in prev: k = 'settle'
        if 'hp2' in s and 'hp2' not in prev: k = 'paragraph'
        if 'clear' in s and 'clear' not in prev: k = 'clear'
        pb = prev.split(' bg')[-1] if prev else None; nb = s.split(' bg')[-1]
        if k: ev.append((k, t))
        elif pb is not None and pb != nb: ev.append(('slide', t))
        prev = s
    out = []
    for k, t in ev:
        d = [b - a for a, b in zip(f, f[1:]) if t <= a <= t + 3000]
        if not d: continue
        out.append((k, round(t / 1000, 1), len(d), round(statistics.mean(d), 1), round(max(d), 1), sum(x > 34 for x in d), sum(x > 50 for x in d)))
    return out
async def main():
    root, cpu, cap = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    f, c = await one(root, cpu, 27, cap)
    print(root, 'cpu x%g' % cpu)
    print('  event      at(s)  frames  mean_ms  max_ms  >34ms  >50ms   (3 s after each event)')
    for r in windows(f, c): print('  %-10s %5.1f %7d %8.1f %7.1f %6d %6d' % r)
asyncio.run(main())
