"""Browser tests of /resources/access/ against the test site. Usage: test_ui.py <test dir> <shots dir>"""
import asyncio, json, os, re, sys
from playwright.async_api import async_playwright
T, SH = sys.argv[1], sys.argv[2]; B = 'http://localhost:8771'; MAIL = T + '/mail.jsonl'; ME = 'mujib@collaborativearchitecture.com'
os.makedirs(SH, exist_ok=True); res = []
def ok(n, c, x=''): res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + n + ((' :: ' + str(x)[:300]) if x and not c else ''))
def mails(): return [json.loads(l) for l in open(MAIL)] if os.path.exists(MAIL) else []
async def loaded(q):
    for _ in range(60):
        if await q.eval_on_selector('.dv img', 'e => e.naturalWidth') > 0: return
        await q.wait_for_timeout(150)
    raise Exception('sheet picture did not load')
async def run(pw, name, vp, mobile):
    b = await pw.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')
    cx = await b.new_context(viewport=vp, is_mobile=mobile, has_touch=mobile, accept_downloads=True); p = await cx.new_page(); errs = []
    p.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None); p.on('pageerror', lambda e: errs.append(str(e)))
    shot = lambda n: p.screenshot(path=f'{SH}/{name}-{n}.png')
    await p.goto(B + '/resources/'); await p.wait_for_timeout(600); await shot('00-landing')
    hrefs = await p.eval_on_selector_all('.doors a', 'a => a.map(x => x.getAttribute("href"))')
    ok(name + ' landing: doors lead to the restricted areas', '/resources/access/#client' in hrefs and '/resources/access/#studio' in hrefs and '/resources/access/#consultant' in hrefs, hrefs)
    await p.click('a[href="/resources/access/#studio"]'); await p.wait_for_selector('form[data-si=studio]'); await shot('01-studio-gate')
    await p.fill('input[name=e]', ME); await p.fill('input[name=c]', 'nope'); await p.click('.sbtn'); await p.wait_for_selector('[data-err]:not([hidden])')
    ok(name + ' studio: wrong password shows a message', 'not right' in await p.inner_text('[data-err]'))
    await p.fill('input[name=c]', 'test-pass-123'); await p.click('.sbtn'); await p.wait_for_selector('.items'); await shot('02-studio-list')
    ok(name + ' studio: list after sign-in', 'Issue access code' in await p.inner_text('.items'))
    await p.click('a[href="#studio-issue"]'); await p.wait_for_selector('form[data-ic]'); await shot('03-issue')
    await p.click('form[data-ic] .sbtn'); ok(name + ' issue: empty form refused', not await p.is_hidden('form[data-ic] [data-err]'))
    em = f'{name}@client.com'
    await p.fill('input[name=n]', 'Sara Khan'); await p.fill('input[name=m]', em); await p.fill('input[name=o]', 'Example Developments'); await p.fill('input[name=p]', 'Riyadh villa')
    await p.click('input[name=area][value=client] + span'); await p.click('.chk span'); n0 = len(mails()); await p.click('form[data-ic] .sbtn'); await p.wait_for_selector('.icc b'); await shot('04-issued')
    code = (await p.inner_text('.icc > b')).strip(); out = await p.inner_text('#ic-out')
    ok(name + ' issue: code shown, mails confirmed', re.fullmatch(r'[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}', code) and 'has been sent to' in out and 'has gone to' in out, out)
    ok(name + ' issue: invitation mailed', any(code in x['body'] and x['to'] == em for x in mails()[n0:]))
    await p.goto(B + '/resources/access/#studio'); await p.wait_for_selector('.items')
    ok(name + ' studio: only the one task and the studio documents', (await p.locator('.items li').count()) == 2 and 'to be supplied' in (await p.inner_text('.items')).lower())
    await p.goto(B + '/resources/access/#studio-register'); await p.wait_for_timeout(500); ok(name + ' studio: no register page', await p.evaluate('location.hash') == '#studio' and await p.locator('table.reg').count() == 0)
    # the invited person, in a separate browser
    c2 = await b.new_context(viewport=vp, is_mobile=mobile, has_touch=mobile, accept_downloads=True); q = await c2.new_page(); q.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None); q.on('pageerror', lambda e: errs.append(str(e)))
    await q.goto(B + '/resources/access/#client-capability'); await q.wait_for_selector('form[data-si=client]')
    ok(name + ' client: a document address without sign-in shows the sign-in', '#client' == await q.evaluate('location.hash')); await q.screenshot(path=f'{SH}/{name}-07-client-gate.png')
    await q.fill('input[name=e]', em); await q.fill('input[name=c]', code); await q.click('.sbtn'); await q.wait_for_selector('.items'); await q.screenshot(path=f'{SH}/{name}-08-client-list.png')
    t = await q.inner_text('#app'); ok(name + ' client: three documents, validity shown', all(x.lower() in t.lower() for x in ['Capability Statement', 'Project Enquiry Form', 'Ethical Framework', 'Access valid until']), t)
    await q.click('a[href="#client-ethics"]'); await q.wait_for_selector('.dv img'); await loaded(q); await q.wait_for_timeout(700); await q.screenshot(path=f'{SH}/{name}-09-ethics.png')
    n = await q.eval_on_selector_all('.dv img', 'a => a.length'); ok(name + ' viewer: 12 sheets of the Ethical Framework (quote page and red last page left out)', n == 12, n)
    srcs = await q.eval_on_selector_all('.dv img', 'a => a.map(x => +x.src.split("p=").pop())'); ok(name + ' viewer: sheets 1, 3 to 13 (no 2, no 14)', srcs == [1] + list(range(3, 14)), srcs)
    async with q.expect_download() as d: await q.click('.dbar [data-dl]')
    dl = await d.value; path = await dl.path(); ok(name + ' download: the PDF arrives', dl.suggested_filename == 'CA-ETHICS-Ethical-Framework.pdf' and open(path, 'rb').read(5) == b'%PDF-', dl.suggested_filename)
    await q.goto(B + '/resources/access/#client-capability'); await q.wait_for_selector('.dv img'); await loaded(q); await q.wait_for_timeout(700); await q.screenshot(path=f'{SH}/{name}-10-capability.png')
    srcs = await q.eval_on_selector_all('.dv img', 'a => a.map(x => +x.src.split("p=").pop())'); ok(name + ' capability viewer: all 77 sheets, quote page (8) included', srcs == list(range(1, 78)), srcs[:10])
    bad = await q.eval_on_selector_all('.dv img', 'a => a.filter(x => x.complete && !x.naturalWidth).length'); ok(name + ' capability viewer: no broken sheet', bad == 0, bad)
    await q.goto(B + '/resources/access/#architect-on-record-framework'); await q.wait_for_selector('form[data-si=aor]'); ok(name + ' client cannot open the architect on record area', True); await q.screenshot(path=f'{SH}/{name}-11-aor-gate.png')
    await q.goto(B + '/resources/access/#consultant'); await q.wait_for_selector('.halves'); await q.screenshot(path=f'{SH}/{name}-12-consultant.png')
    await p.goto(B + '/resources/access/#studio'); await p.wait_for_selector('[data-out]')
    await p.click('[data-out]'); await p.wait_for_selector('form[data-si=studio]'); ok(name + ' studio: sign out', True)
    errs = [e for e in errs if '401 (Unauthorized)' not in e]   # refused sign-ins and refused sheets are the server doing its work
    ok(name + ' no console or policy errors', not errs, errs); await b.close()
async def main():
    async with async_playwright() as pw:
        await run(pw, 'desktop', {'width': 1440, 'height': 900}, False); await run(pw, 'mobile', {'width': 390, 'height': 844}, True)
    print('\n%d of %d passed' % (sum(res), len(res))); sys.exit(0 if all(res) else 1)
asyncio.run(main())
