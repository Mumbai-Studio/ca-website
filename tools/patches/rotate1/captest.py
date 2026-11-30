import asyncio, sys, os
sys.path.insert(0, '/home/claude/ca-website/tools/patches/sectors1')
from render import serve
from playwright.async_api import async_playwright
s, port = serve('/home/claude/r1/full', ['/home/claude/ca-website/public'])
T = "()=>{const h=document.querySelector('.hero h1');return h?h.innerText.replace(/\\n/g,' / ')+' ['+h.className+'] hero:'+document.querySelector('.hero').className:null}"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--no-proxy-server'])
        for mobile in (False, True):
            vp = {'width': 390, 'height': 760} if mobile else {'width': 1440, 'height': 810}
            seen = {}; errs = []
            for i in range(9):
                ctx = await b.new_context(viewport=vp, is_mobile=mobile, has_touch=mobile, user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36')
                await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>false});try{localStorage.setItem('ca-consent','essential')}catch(e){}")
                await ctx.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url else r.abort())
                pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:150]))
                await pg.goto(f'http://127.0.0.1:{port}/', wait_until='domcontentloaded'); await pg.wait_for_timeout(3300)
                t = await pg.evaluate(T); k = t.split(' [')[0]; seen[k] = seen.get(k, 0) + 1
                if i == 0:
                    log = ['opened: ' + t]
                    await pg.wait_for_timeout(3600); log.append('after the preloader and 1.5 s: ' + await pg.evaluate(T))
                    last = k
                    for r in range(4):
                        await pg.evaluate("scrollTo(0, document.body.scrollHeight*0.5)"); await pg.wait_for_timeout(900)
                        await pg.evaluate("scrollTo(0,0)"); await pg.wait_for_timeout(500); a = await pg.evaluate(T)
                        await pg.wait_for_timeout(2400); c = await pg.evaluate(T)
                        assert a.split(' [')[0] != last, 'same caption twice'; last = a.split(' [')[0]
                        assert 'settled' not in a.split('hero:')[1] and 'settled' in c.split('hero:')[1], (a, c)
                        log.append(f'back at the top {r + 1}: {a}  ->  {c.split("hero:")[1]}')
                    await pg.reload(wait_until='domcontentloaded'); await pg.wait_for_timeout(1500); log.append('reload inside the visit: ' + await pg.evaluate(T))
                    await pg.evaluate("document.querySelector('a[href=\"/studio/\"],a[href$=\"/studio/\"]').click()"); await pg.wait_for_timeout(2500)
                    log.append('went to: ' + await pg.evaluate("location.pathname"))
                    await pg.evaluate("history.back()"); await pg.wait_for_timeout(2500); log.append('back to Home: ' + str(await pg.evaluate(T)))
                    print('mobile' if mobile else 'desktop'); print('  ' + '\n  '.join(log))
                await ctx.close()
            print('  nine fresh visits:', seen, '| script errors:', errs)
        await b.close()
asyncio.run(main())
