import asyncio, sys, json, os
sys.path.insert(0, os.path.dirname(__file__))
from run import handler, INIT, SITE, CHROME
from playwright.async_api import async_playwright
JS = """(() => { const q = s => document.querySelector(s); const r = e => { if (!e) return null; const b = e.getBoundingClientRect(), c = getComputedStyle(e); return [Math.round(b.x), Math.round(b.y), Math.round(b.width), Math.round(b.height), c.opacity, c.transform]; };
  return { h1: r(q('.hero h1')), def: r(q('.hero .def')), k: r(q('.hero .hero-k')), foot: r(q('.hero-foot')), cls: q('.hero').className }; })()"""
async def main(root, w, h, mobile):
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path=CHROME)
        cx = await b.new_context(viewport={'width': w, 'height': h}, is_mobile=mobile, has_touch=mobile)
        await cx.add_init_script(INIT.replace('window.__capR', '0.5')); await cx.route('**/*', handler(root))
        p = await cx.new_page(); await p.goto(SITE + '/'); res = []
        for t in [7, 14, 22]:
            await p.wait_for_timeout(7000 if t == 7 else 7000 if t == 14 else 8000)
            res.append(await p.evaluate(JS))
        await b.close(); return res
for w, h, m in [(1440, 900, False), (1920, 1080, False), (768, 1024, True), (844, 390, True)]:
    a = asyncio.run(main(os.environ.get('OLDROOT','live'), w, h, m)); n = asyncio.run(main(os.environ.get('NEWROOT','new'), w, h, m))
    same = all({k: v for k, v in x.items() if k != 'cls'} == {k: v for k, v in y.items() if k != 'cls'} for x, y in zip(a, n))
    print(f'{w}x{h}', 'SAME' if same else 'DIFF'); 
    if not same: print(json.dumps(a), '\n', json.dumps(n))
    print('  classes live:', [x['cls'] for x in a], ' new:', [y['cls'] for y in n])
