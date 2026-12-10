import asyncio, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from run import handler, INIT, SITE, CHROME
from playwright.async_api import async_playwright
async def main(root, slug, out, w=390, h=844, mobile=True):
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path=CHROME)
        cx = await b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=mobile, has_touch=mobile)
        await cx.add_init_script(INIT.replace('window.__capR', '0.1')); await cx.route('**/*', handler(root))
        p = await cx.new_page(); await p.goto(SITE + '/work/' + slug + '/'); await p.wait_for_timeout(3500)
        for sel, nm in [('dl.facts', 'facts'), ('dl.credits', 'credits')]:
            el = p.locator(sel).first
            if await el.count():
                vis = await el.is_visible(); print(sel, 'visible:', vis, await el.bounding_box())
                if vis:
                    await el.scroll_into_view_if_needed(); await p.wait_for_timeout(900); await el.screenshot(path=f'{out}-{nm}.png')
        await b.close()
asyncio.run(main(sys.argv[1], sys.argv[2], sys.argv[3], *( [int(sys.argv[4]), int(sys.argv[5]), sys.argv[6] == 'm'] if len(sys.argv) > 4 else [])))
