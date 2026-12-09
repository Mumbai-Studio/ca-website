import asyncio, re
from playwright.async_api import async_playwright
OLD = open('/home/claude/base/press1/upload/.htaccess').read().split('Content-Security-Policy "')[1].split('"')[0]
NEW = (OLD.replace("https://www.googletagmanager.com https://challenges.cloudflare.com; style-src", "https://www.googletagmanager.com https://challenges.cloudflare.com https://www.clarity.ms https://*.clarity.ms; style-src")
          .replace("img-src 'self' data: blob: https://www.google-analytics.com https://www.googletagmanager.com;", "img-src 'self' data: blob: https://www.google-analytics.com https://www.googletagmanager.com https://*.clarity.ms https://c.bing.com;")
          .replace("connect-src 'self' https://*.google-analytics.com https://*.analytics.google.com https://www.googletagmanager.com https://challenges.cloudflare.com;", "connect-src 'self' https://*.google-analytics.com https://*.analytics.google.com https://www.googletagmanager.com https://challenges.cloudflare.com https://*.clarity.ms https://c.bing.com;"))
assert NEW.count('clarity') == 4, NEW
open('/home/claude/cl-test/csp-new.txt','w').write(NEW)
S = 'https://collaborativearchitecture.test'
res = []
def ok(n, c, x=''): res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + n + ('' if c else ' :: ' + str(x)))
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')
        async def ctx(csp):
            cx = await b.new_context(); reqs = []
            async def page_route(r):
                u = r.request.url
                if u.endswith('/site-config.js'): return await r.fulfill(body=open('/home/claude/cl-test/site-config.js').read(), content_type='text/javascript')
                if u.endswith('/harness.js'): return await r.fulfill(body=open('/home/claude/cl-test/harness.js').read(), content_type='text/javascript')
                return await r.fulfill(body=open('/home/claude/cl-test/page.html').read(), content_type='text/html', headers={'Content-Security-Policy': csp})
            await cx.route(S + '/**', page_route)
            async def ext(r):
                reqs.append(r.request.url)
                if 'clarity.ms/tag/' in r.request.url:
                    # stand-in for Clarity's tag: process the queue, set its first-party cookie, and fetch one more resource as the real tag does
                    return await r.fulfill(body='window.__claritySeen=(window.clarity.q||[]).map(a=>JSON.stringify([].slice.call(a)));document.cookie="_clck=test; path=/";fetch("https://k.clarity.ms/collect",{method:"POST",mode:"no-cors",body:"x"}).catch(()=>{});', content_type='text/javascript')
                return await r.fulfill(body='', status=204)
            await cx.route(re.compile(r'https://([a-z0-9-]+\.)*(clarity\.ms|bing\.com|googletagmanager\.com|google-analytics\.com)/.*'), ext)
            return cx, reqs
        async def viol(p): return await p.evaluate('window.__v||[]')
        INIT = "window.__v=[];document.addEventListener('securitypolicyviolation',e=>window.__v.push(e.blockedURI))"
        for label, csp in [('new security policy', NEW), ('current security policy', OLD)]:
            cx, reqs = await ctx(csp); await cx.add_init_script(INIT); p = await cx.new_page()
            await p.goto(S + '/'); await p.wait_for_timeout(400)
            cl = lambda: [u for u in reqs if 'clarity' in u]
            if label == 'new security policy':
                ok('first visit: cookie box shown, no Clarity before a choice', await p.is_visible('#ck') and not cl(), reqs)
                await p.click('[data-ck-ess]'); await p.wait_for_timeout(300); ok('"Essential only": no Clarity', not cl(), reqs)
                await p.evaluate('window.__za(true)'); await p.click('[data-ck-all]'); await p.wait_for_timeout(800)
                tag = [u for u in cl() if '/tag/' in u]; ok('"Accept all": Clarity tag requested with the project ID', tag == ['https://www.clarity.ms/tag/zqcy1zr68s'], cl())
                seen = await p.evaluate('window.__claritySeen||[]'); ok('consent sent to Clarity: analytics granted, ads denied', any('"consentv2"' in s and '"analytics_Storage":"granted"' in s and '"ad_Storage":"denied"' in s for s in seen), seen)
                ok('Clarity collection allowed by the new policy', any('k.clarity.ms/collect' in u for u in reqs) and not await viol(p), (reqs, await viol(p)))
                ok('Google Analytics still starts with it', any('googletagmanager.com/gtag/js' in u for u in reqs), reqs)
                n0 = len(tag); await p.reload(); await p.wait_for_timeout(800)
                ok('next visit with consent stored: Clarity starts by itself', len([u for u in cl() if '/tag/' in u]) == n0 + 1, cl())
                ok('the cookie box stays closed', not await p.is_visible('#ck'))
                await p.evaluate('window.__za(true)'); await p.click('[data-ck-ess]'); await p.wait_for_timeout(300)
                q = await p.evaluate('(window.clarity&&window.clarity.q||[]).map(a=>JSON.stringify([].slice.call(a)))')
                ok('withdrawing consent tells Clarity "denied"', any('"analytics_Storage":"denied"' in s for s in q), q)
                ok('withdrawing consent removes the _clck cookie', '_clck' not in await p.evaluate('document.cookie'), await p.evaluate('document.cookie'))
                await p.evaluate('window.__za(true)'); await p.click('[data-ck-all]'); await p.wait_for_timeout(300)
                q = await p.evaluate('(window.clarity&&window.clarity.q||[]).map(a=>JSON.stringify([].slice.call(a)))')
                ok('accepting again grants again (no second tag)', q and '"analytics_Storage":"granted"' in q[-1] and len([u for u in cl() if '/tag/' in u]) == n0 + 1, q[-2:])
                p2 = await cx.new_page(); await p2.add_init_script(INIT)
                await p2.goto(S + '/resources/access/'); await p2.wait_for_timeout(500)
                ok('Resources sign-in page: no Clarity even with consent', await p2.evaluate('!window.__caCl && !document.querySelector("script[src*=clarity]")'))
                ok('box text names Microsoft Clarity', 'Google Analytics and Microsoft Clarity' in await p.inner_text('#ck'))
            else:
                await p.click('[data-ck-all]'); await p.wait_for_timeout(800)
                ok('with the current policy Clarity is blocked (so the host edit is needed)', any('clarity' in u for u in await viol(p)), await viol(p))
            await cx.close()
        await b.close()
    print(f'{sum(res)} of {len(res)} passed')
asyncio.run(main())
