import asyncio, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from run import handler, INIT, SITE, CHROME
from playwright.async_api import async_playwright
async def main(root, choice):
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path=CHROME)
        cx = await b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
        init = INIT.replace('window.__capR', '0.1').replace("'essential'", repr(choice))
        await cx.add_init_script("Object.defineProperty(Navigator.prototype,'webdriver',{get:()=>false})"); await cx.add_init_script(init)
        h = handler(root); seen = []
        async def r(route):
            if 'clarity.ms' in route.request.url or 'googletagmanager' in route.request.url: seen.append(route.request.url)
            return await h(route)
        await cx.route('**/*', r); p = await cx.new_page(); await p.goto(SITE + '/'); await p.wait_for_timeout(9000)
        ck = await p.evaluate("!document.querySelector('#ck') || document.querySelector('#ck').hidden"); await b.close()
        print(root, 'consent=' + choice, '| cookie box hidden:', ck, '| analytics requests:', [u.split('?')[0] for u in seen])
for c in ['essential', 'all']: asyncio.run(main(sys.argv[1], c))
