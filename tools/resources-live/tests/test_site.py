"""The live pages before and after the patch: the menu and Home's "Go to" list, on four screens. Usage: test_site.py <base|patched> <shots dir>
(serve first with check.py serve: base = the live package alone, patched = the patch's upload folder over it)"""
import asyncio, json, sys
from playwright.async_api import async_playwright
mode, SH = sys.argv[1:3]; B = 'http://localhost:8770'
VIEWS = [('desktop', 1440, 900, False), ('laptop', 1280, 720, False), ('phone', 390, 844, True), ('small', 360, 640, True)]
async def main():
    out = {}
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')
        for name, w, h, mob in VIEWS:
            cx = await b.new_context(viewport={'width': w, 'height': h}, is_mobile=mob, has_touch=mob, user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36')
            await cx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>false});try{localStorage.setItem('ca-consent','essential')}catch(e){}")   # as in the repository's earlier page tests: the site holds back from automated browsers
            p = await cx.new_page(); errs = []
            p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'Failed to load resource' not in m.text else None); p.on('pageerror', lambda e: errs.append(str(e)))
            await cx.route(lambda u: not u.startswith(B), lambda r: r.abort()); await p.goto(B + '/studio/', wait_until='domcontentloaded'); await p.wait_for_timeout(4500)
            await p.evaluate("() => { const e = document.getElementById('menu'); e.inert = false; e.hidden = false; e.classList.add('open'); }"); await p.wait_for_timeout(1200)   # what the site's own script does on the menu button (this package lacks five unchanged script files, so the button is opened by hand here); await p.screenshot(path=f'{SH}/{mode}-{name}-menu.png')
            m = await p.evaluate('''() => { const n = document.querySelector('.menu-links'), pn = n.parentElement, r = n.getBoundingClientRect(), s = document.querySelector('.menu-sec').getBoundingClientRect();
                return { links: [...n.querySelectorAll('a')].map(a => a.textContent.trim()), top: Math.round(r.top), bottom: Math.round(r.bottom), secBottom: Math.round(s.bottom), vh: innerHeight, font: getComputedStyle(n.querySelector('a')).fontSize, scrollH: pn.scrollHeight, clientH: pn.clientHeight }; }''')
            nav = None
            if mode == 'patched':
                await p.click('.menu-links a[data-nav=resources]'); await p.wait_for_timeout(1500); nav = p.url
            await p.goto(B + '/', wait_until='domcontentloaded'); await p.wait_for_timeout(5500)
            g = await p.evaluate('''() => { const x = document.querySelector('.xm'); if (!x) return null; x.scrollIntoView({block: 'start', behavior: 'instant'}); const l = x.querySelector('.xm-l'), r = l.getBoundingClientRect(), s = x.getBoundingClientRect();
                return { links: [...l.querySelectorAll('a')].map(a => a.textContent.trim()), listH: Math.round(r.height), listBottom: Math.round(r.bottom - s.top), secH: Math.round(s.height), overflowX: document.documentElement.scrollWidth > innerWidth }; }''')
            await p.wait_for_timeout(900); await p.screenshot(path=f'{SH}/{mode}-{name}-goto.png')
            out[name] = {'menu': m, 'goto': g, 'errors': errs[:4], 'resources_opens': nav}; await cx.close()
        await b.close()
    json.dump(out, open(f'{SH}/{mode}.json', 'w'), indent=1)
    for k, v in out.items(): print(mode, k, 'menu', len(v['menu']['links']), 'links, bottom', v['menu']['bottom'], 'sec', v['menu']['secBottom'], 'of', v['menu']['vh'], 'font', v['menu']['font'], 'scroll', v['menu']['scrollH'], '/', v['menu']['clientH'], '| goto', v['goto'] and (len(v['goto']['links']), v['goto']['listBottom'], v['goto']['secH'], v['goto']['overflowX']), '| errors', len(v['errors']), v['errors'][:1], '|', v['resources_opens'])
asyncio.run(main())
