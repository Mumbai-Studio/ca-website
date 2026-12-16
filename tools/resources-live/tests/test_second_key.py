"""Browser tests of the restricted sections (second key) inside Project Resources · Client and · Consultant.
The test site needs a document listed for the Client restricted section (area pclient2) named test-inner.
Usage: test_second_key.py <test dir> <shots dir>"""
import asyncio, os, sys
from playwright.async_api import async_playwright
sys.argv = sys.argv[:3]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test_project.py')).read().split('async def run(pw):')[0]
exec(src)   # ok, mails, issue, signin, B, ME, CH, SH, res

async def run(pw):
    b = await pw.chromium.launch(executable_path=CH); errs = []
    def watch(pg): pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None); pg.on('pageerror', lambda e: errs.append(str(e)))
    p = await (await b.new_context(viewport={'width': 1440, 'height': 900})).new_page(); watch(p)
    await p.goto(B + '/resources/access/#studio'); await p.wait_for_selector('form[data-si=studio]')
    await p.fill('input[name=e]', ME); await p.fill('input[name=c]', 'test-pass-123'); await p.click('.sbtn'); await p.wait_for_selector('.items')
    await p.goto(B + '/resources/access/#studio-issue'); await p.wait_for_selector('form[data-ic]')
    labels = await p.eval_on_selector_all('.opt span', 'a => a.map(x => x.textContent)')
    ok('issue form offers the two second keys', 'Project Resources · Client · Restricted (second key)' in labels and 'Project Resources · Consultant · Restricted (second key)' in labels, labels)
    A, Bm = 'anna@client.com', 'ben@client.com'
    part = await issue(p, 'Anna', A, 'pclient'); key = await issue(p, 'Anna', A, 'pclient2')
    ok('the studio sees “Second key issued”, valid 7 days', 'SECOND KEY ISSUED' in (await p.inner_text('.icc')).upper() and '7 DAYS' in (await p.inner_text('.icc')).upper())
    await p.screenshot(path=f'{SH}/k-issued.png')
    bpart = await issue(p, 'Ben', Bm, 'pclient'); bkey = await issue(p, 'Ben', Bm, 'pclient2'); ckey = await issue(p, 'Anna', A, 'pcons2')
    inv = [m for m in mails() if m['to'] == A and 'second key' in m['subject']]
    ok('invitation: second key, 7 days, part first', inv and '(valid 7 days)' in inv[0]['subject'] and 'Sign in to Project Resources · Client with your access code' in inv[0]['body'] and key in inv[0]['body'], inv[0] if inv else '')

    q = await (await b.new_context(viewport={'width': 1440, 'height': 900})).new_page(); watch(q)
    await q.goto(B + '/resources/access/#project-client'); await q.wait_for_selector('form[data-si=pclient]')
    j = await q.evaluate("k => fetch('/api/resources.php?a=signin',{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:'g=pclient2&e=anna%40client.com&c='+k}).then(r=>r.json().then(j=>[r.status,j]))", key)
    ok('the second key alone opens nothing (part not open)', j[0] == 401 and 'first' in j[1]['error'], j)
    await signin(q, 'project-client', 'pclient', A, part)
    ok('signed in to the part: the restricted section is locked, with its own key field', await q.locator('form[data-si=pclient2]').count() == 1 and await q.locator('form[data-si=pclient2] input[type=hidden][name=e]').get_attribute('value') == A)
    st = await q.evaluate("fetch('/api/resources.php?a=state',{credentials:'same-origin'}).then(r=>r.json())")
    ok('the part alone does not list the section’s documents', 'test-inner' not in st['docs'] and 'pclient2' not in st['areas'], list(st['docs']))
    r = await q.evaluate("fetch('/api/resources.php?a=page&g=pclient2&d=test-inner&p=1',{credentials:'same-origin'}).then(r=>r.status)")
    ok('a sheet of the section is refused with the part’s code only', r == 401, r)
    await q.screenshot(path=f'{SH}/k-locked.png', full_page=True)
    async def key_in(k):
        await q.fill('form[data-si=pclient2] input[name=c]', k); await q.click('form[data-si=pclient2] .sbtn'); await q.wait_for_timeout(900)
        return await q.inner_text('.inr')
    t = await key_in(ckey); ok('the Consultant second key does not open the Client section', 'not right' in t and await q.locator('form[data-si=pclient2]').count() == 1, t)
    t = await key_in(bkey); ok('another person’s second key does not open it', 'not right' in t, t)
    j = await q.evaluate("k => fetch('/api/resources.php?a=signin',{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:'g=pclient2&e=ben%40client.com&c='+k}).then(r=>r.json().then(j=>[r.status,j]))", bkey)
    ok('a second key for another email is refused, even with its own email', j[0] == 403, j)
    t = await key_in(key)
    ok('the right second key opens the section and lists its document', 'Test document of the restricted section' in t and 'SECOND KEY VALID UNTIL' in t.upper(), t)
    await q.screenshot(path=f'{SH}/k-open.png', full_page=True)
    await q.click('.inr a[href="#project-client-restricted-test-inner"]'); await q.wait_for_selector('.dv img'); await q.wait_for_timeout(800)
    ok('the section’s document opens in the viewer', await q.evaluate("document.querySelector('.dv img').naturalWidth") > 0)
    async with q.expect_download() as dl: await q.click('.dbar [data-dl]')
    ok('and downloads', (await dl.value).suggested_filename.endswith('.pdf'))
    await q.click('.back'); await q.wait_for_selector('.inr')
    await q.click('[data-out=pclient2]'); await q.wait_for_timeout(800)
    ok('Close section locks it again, the part stays open', await q.locator('form[data-si=pclient2]').count() == 1 and await q.locator('[data-out=pclient]').count() == 1)
    t = await key_in(key)
    await q.click('[data-out=pclient]'); await q.wait_for_timeout(800)
    st = await q.evaluate("fetch('/api/resources.php?a=state',{credentials:'same-origin'}).then(r=>r.json())")
    ok('signing out of the part closes the section too', not st['areas'] or 'pclient2' not in st['areas'], st['areas'])
    # Consultant section, and a part where there is none
    await signin(q, 'project-consultant', 'pcons', A, await issue(p, 'Anna', A, 'pcons'))
    ok('Consultant part has its restricted section', await q.locator('form[data-si=pcons2]').count() == 1)
    await signin(q, 'project-supplier', 'psupp', A, await issue(p, 'Anna', A, 'psupp'))
    ok('Supplier / Vendor has none', await q.locator('.inr').count() == 0)
    ok('no script errors', not [e for e in errs if 'favicon' not in e and '401' not in e and '403' not in e], errs[:5])
    await b.close()

async def main():
    async with async_playwright() as pw: await run(pw)
    print(sum(res), 'of', len(res), 'passed')
asyncio.run(main())
