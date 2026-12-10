import asyncio, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from run import handler, INIT, SITE, CHROME
from playwright.async_api import async_playwright
JS = """async () => { while (!(document.querySelector('.hero') || {classList: {contains: () => false}}).classList.contains('hp2')) await new Promise(r => setTimeout(r, 20));
  const t0 = performance.now(), out = []; const s = document.querySelector('.hero .hero-s'), k = document.querySelector('.hero .hero-k'), f = document.querySelector('.hero-foot');
  while (performance.now() - t0 < 2600) { const r = s.getBoundingClientRect(), q = k.getBoundingClientRect(), g = f.getBoundingClientRect();
    out.push([Math.round(performance.now() - t0), Math.round(r.x), Math.round(r.y), Math.round(r.bottom), getComputedStyle(s).opacity.slice(0, 4), Math.round(q.bottom), Math.round(g.y), Math.round(g.height)]);
    await new Promise(r => setTimeout(r, 100)); } return out; }"""
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path=CHROME)
        cx = await b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
        await cx.add_init_script(INIT.replace('window.__capR', '0.5')); await cx.route('**/*', handler('final-site'))
        p = await cx.new_page(); await p.goto(SITE + '/')
        print('ms  para_x para_top para_bottom opacity | line_bottom foot_top foot_h')
        for r in await p.evaluate(JS): print(r)
        await b.close()
asyncio.run(main())
