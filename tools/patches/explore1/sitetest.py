import asyncio, sys, os
sys.path.insert(0, '/home/claude/ca-website/tools/patches/sectors1')
from render import serve
from playwright.async_api import async_playwright
OBS = """window.__l=[];window.__c=0;new PerformanceObserver(l=>l.getEntries().forEach(e=>__l.push([Math.round(e.startTime),e.size,e.element?e.element.tagName:'?']))).observe({type:'largest-contentful-paint',buffered:true});
new PerformanceObserver(l=>l.getEntries().forEach(e=>{if(!e.hadRecentInput)__c+=e.value})).observe({type:'layout-shift',buffered:true});"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--no-proxy-server'])
        for root in ('/home/claude/r1/full', '/home/claude/e1/full'):
            s, port = serve(root, ['/home/claude/ca-website/public'])
            for name, vp, mob in (('desktop', {'width': 1440, 'height': 810}, False), ('mobile', {'width': 390, 'height': 760}, True)):
                for later in (False, True):
                    ctx = await b.new_context(viewport=vp, is_mobile=mob, has_touch=mob, device_scale_factor=2 if mob else 1, user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36')
                    await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>false});try{localStorage.setItem('ca-consent','essential');" + ("sessionStorage.setItem('ca-pl','1');" if later else "") + "}catch(e){};" + OBS)
                    await ctx.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url else r.abort())
                    pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:150]))
                    await pg.goto(f'http://127.0.0.1:{port}/', wait_until='domcontentloaded'); await pg.wait_for_timeout(6000)
                    r = await pg.evaluate("()=>({l:__l[__l.length-1],n:__l.length,c:+__c.toFixed(4),h:document.documentElement.scrollHeight})")
                    if later:
                        lt = await pg.evaluate("""async()=>{let n=0,mx=0;const o=new PerformanceObserver(l=>l.getEntries().forEach(e=>{n++;mx=Math.max(mx,e.duration)}));o.observe({type:'longtask'});
                          const H=document.documentElement.scrollHeight;for(let y=0;y<H;y+=innerHeight){scrollTo({top:y,behavior:'instant'});await new Promise(r=>setTimeout(r,350))}
                          for(let y=H;y>=0;y-=innerHeight){scrollTo({top:y,behavior:'instant'});await new Promise(r=>setTimeout(r,200))}o.disconnect();return [n,Math.round(mx),+__c.toFixed(4)]}""")
                        r['scroll'] = lt
                    extra = ''
                    if 'e1' in root and later:
                        await pg.evaluate("document.querySelector('.xm').scrollIntoView()"); await pg.wait_for_timeout(1500)
                        await pg.screenshot(path=f'/home/claude/e1/t/final-{name}.png')
                        x = await pg.evaluate("()=>{const x=document.querySelector('.xm'),r=x.getBoundingClientRect(),i=x.querySelector('.xm-in').getBoundingClientRect();return [Math.round(r.top),Math.round(r.height),innerHeight,Math.round(i.top),Math.round(i.bottom),getComputedStyle(x.querySelector('.xm-i')).animationName,[...x.querySelectorAll('a')].map(a=>a.getAttribute('href')).join(' ')]}")
                        await pg.click('.xm-b'); await pg.wait_for_timeout(2200)
                        nt = await pg.evaluate("[Math.round(document.querySelector('.xm').nextElementSibling.getBoundingClientRect().top),document.querySelector('.xm').nextElementSibling.getAttribute('aria-label')]")
                        await pg.go_back() if False else None
                        await pg.evaluate("document.querySelector('.xm').scrollIntoView()"); await pg.wait_for_timeout(800)
                        locs = []
                        for href in ('/lab/', '/lab/newsletters/', '/news/'):
                            await pg.goto(f'http://127.0.0.1:{port}/', wait_until='domcontentloaded'); await pg.wait_for_timeout(2500)
                            await pg.evaluate("document.querySelector('.xm').scrollIntoView()"); await pg.wait_for_timeout(700)
                            await pg.click(f'.xm-l a[href="{href}"]'); await pg.wait_for_timeout(2500); locs.append(await pg.evaluate("location.pathname + ' ' + (document.querySelector('h1')||{innerText:''}).innerText.replace(/\\n/g,' ').slice(0,40)"))
                        await pg.goto(f'http://127.0.0.1:{port}/', wait_until='domcontentloaded'); await pg.wait_for_timeout(2500)
                        lg = await pg.evaluate("(a=>[a.href,a.target,a.rel,a.innerHTML])(document.querySelector('.xm-l a[target]'))")
                        nw = await pg.evaluate("(a=>[a.innerHTML,getComputedStyle(a.querySelector('i')).fontStyle,getComputedStyle(a.querySelector('i')).animationName])(document.querySelector('.xm-l a[href=\"/news/\"]'))")
                        extra = f'\n   section {x}\n   box -> {nt}\n   links -> {locs}\n   Collaborative Logs {lg}\n   Studio Now {nw}'
                    print(root.split('/')[3], name, 'later' if later else 'first', '| LCP', r['l'], 'of', r['n'], '| CLS', r['c'], '| page height', r['h'], '| full scroll: long tasks, longest ms, CLS', r.get('scroll'), extra, errs)
                    await ctx.close()
            s.shutdown()
        await b.close()
asyncio.run(main())
