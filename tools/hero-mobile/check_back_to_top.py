import asyncio, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from run import handler, INIT, SITE, CHROME
from playwright.async_api import async_playwright
JS = """(() => { const q = s => document.querySelector(s), o = s => q(s) ? getComputedStyle(q(s)).opacity : null;
  return [q('.hero').className, q('.hero h1').innerText.replace(/\\n/g,' '), 'h1 ' + o('.hero h1'), 'line ' + o('.hero .hero-k'), 'para ' + o('.hero .hero-s'), 'def ' + o('.hero .def')].join(' | '); })()"""
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path=CHROME)
        cx = await b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
        await cx.add_init_script(INIT.replace('window.__capR', '0.1')); await cx.route('**/*', handler(os.environ.get('NEWROOT','new')))
        p = await cx.new_page(); await p.goto(SITE + '/')
        await p.wait_for_timeout(8000); print('slide 1     ', await p.evaluate(JS))
        await p.wait_for_timeout(7000); print('slide 2     ', await p.evaluate(JS))
        await p.evaluate('scrollTo(0, innerHeight * 1.5)'); await p.wait_for_timeout(2500)
        await p.evaluate('scrollTo(0, 0)'); await p.wait_for_timeout(600); print('back at top ', await p.evaluate(JS))
        await p.wait_for_timeout(3500); print('settled     ', await p.evaluate(JS))
        await b.close()
asyncio.run(main())
