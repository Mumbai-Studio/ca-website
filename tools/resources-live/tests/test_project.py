"""Browser tests of Project Resources (patch project1) against the test site, with screenshots for the review.
Usage: test_project.py <test dir> <shots dir>"""
import asyncio, json, os, re, sys
from playwright.async_api import async_playwright
T, SH = sys.argv[1], sys.argv[2]; B = 'http://localhost:8771'; MAIL = T + '/mail.jsonl'; ME = 'mujib@collaborativearchitecture.com'
os.makedirs(SH, exist_ok=True); res = []
def ok(n, c, x=''): res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + n + ((' :: ' + str(x)[:300]) if x and not c else ''))
def mails(): return [json.loads(l) for l in open(MAIL)] if os.path.exists(MAIL) else []
CH = '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'

async def issue(p, name, email, area):
    await p.goto(B + '/resources/access/#studio-issue'); await p.wait_for_selector('form[data-ic]')
    if await p.locator('.icc').count(): await p.click('[data-ic-new]')
    await p.fill('input[name=n]', name); await p.fill('input[name=m]', email); await p.fill('input[name=o]', 'Example Co'); await p.fill('input[name=p]', 'Juhu residence')
    await p.click(f'input[name=area][value={area}] + span'); await p.click('.chk span'); await p.click('form[data-ic] .sbtn'); await p.wait_for_selector('.icc b')
    return (await p.inner_text('.icc > b')).strip()

async def signin(q, route, g, email, code):
    await q.goto(B + '/resources/access/#' + route); await q.wait_for_selector(f'form[data-si={g}]')
    await q.fill(f'form[data-si={g}] input[name=e]', email); await q.fill(f'form[data-si={g}] input[name=c]', code); await q.click(f'form[data-si={g}] .sbtn')
    for _ in range(40):
        if await q.locator('.items').count() or await q.locator('[data-err]:not([hidden])').count() or await q.locator('.dv').count(): break
        await q.wait_for_timeout(150)

async def run(pw):
    b = await pw.chromium.launch(executable_path=CH); errs = []
    def watch(pg): pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None); pg.on('pageerror', lambda e: errs.append(str(e)))
    cx = await b.new_context(viewport={'width': 1440, 'height': 900}); p = await cx.new_page(); watch(p)
    # studio issues codes
    await p.goto(B + '/resources/access/#studio'); await p.wait_for_selector('form[data-si=studio]')
    await p.fill('input[name=e]', ME); await p.fill('input[name=c]', 'test-pass-123'); await p.click('.sbtn'); await p.wait_for_selector('.items')
    await p.goto(B + '/resources/access/#studio-issue'); await p.wait_for_selector('form[data-ic]')
    labels = await p.eval_on_selector_all('.opt span', 'a => a.map(x => x.textContent)')
    ok('issue form lists the four Project Resources areas', all(x in labels for x in ['Project Resources · Client', 'Project Resources · Consultant', 'Project Resources · Contracting Agency', 'Project Resources · Supplier / Vendor']), labels)
    await p.screenshot(path=f'{SH}/d-issue.png', full_page=True)
    codes = {}
    for g, em in [('client', 'cl@client.com'), ('pclient', 'pc@client.com'), ('psupp', 'ps@vendor.com'), ('pcontr', 'pk@contractor.com')]:
        codes[g] = await issue(p, 'Test ' + g, em, g)
    inv = [m for m in mails() if m['to'] == 'pc@client.com']
    ok('invitation names Project Resources · Client and its sign-in address', inv and 'Project Resources · Client' in inv[-1]['body'] and '/resources/access/#project-client' in inv[-1]['body'], inv[-1]['body'] if inv else '')
    cinv = [m for m in mails() if m['to'] == 'cl@client.com']
    ok('Project Resources codes are valid 7 days; Client Resources codes 24 hours', inv and '(valid 7 days)' in inv[-1]['subject'] and 'valid for 7 days' in inv[-1]['body'] and cinv and '(valid 24 hours)' in cinv[-1]['subject'], (inv[-1]['subject'] if inv else '', cinv[-1]['subject'] if cinv else ''))
    await p.screenshot(path=f'{SH}/d-issued.png')

    # public visitor: landing, hub, gate
    c2 = await b.new_context(viewport={'width': 1440, 'height': 900}); q = await c2.new_page(); watch(q)
    await q.goto(B + '/resources/'); await q.wait_for_timeout(500)
    pubs = await q.eval_on_selector_all('nav[aria-label=Public] > *', 'a => a.map(x => [x.tagName, x.textContent, x.getAttribute("href")])')
    ok('Resources page: public list (Mapping Preview as a title only)', pubs == [['A', 'Collaborative Methods', '/resources/collaborative-methods/'], ['SPAN', 'Mapping Preview', None], ['A', 'Sustainability Framework', '/resources/sustainability-framework/'], ['A', 'Supplier Code of Conduct and Responsible Procurement Policy', '/resources/supplier-code-of-conduct/']], pubs)
    await q.goto(B + '/resources/supplier-code-of-conduct/'); await q.wait_for_timeout(400)
    t = await q.inner_text('main'); lk = await q.eval_on_selector_all('.pol-ix a', 'a => a.map(x => x.getAttribute("href"))')
    ok('Supplier Code page: public, without its forms (no fill-in fields, no A2 schedule, no sign-off)', await q.locator('.pol-fill, .ef-fill').count() == 0 and 'Schedule of limits' not in t.split('Contents')[1][:3000] and '#section-a2' not in await q.inner_html('main') and await q.locator('#section-acknowledgement').count() == 0, lk)
    ok('Supplier Code page: links only to the public pages', lk == ['/resources/ethical-framework/', '/resources/sustainability-framework/'], lk)
    await q.goto(B + '/resources/sustainability-framework/'); await q.wait_for_timeout(400)
    ok('Sustainability page: the 15.1 fields are left out', 'Sustainability lead' not in await q.inner_text('main'))
    await q.goto(B + '/resources/'); await q.wait_for_timeout(300)
    doors = await q.eval_on_selector_all('nav[aria-label=Restricted] a', 'a => a.map(x => x.textContent)')
    ok('landing: Project Resources between Consultant and Studio Resources', doors == ['Client Resources', 'Consultant Resources', 'Project Resources', 'Studio Resources'], doors)
    await q.screenshot(path=f'{SH}/d-landing.png')
    await q.goto(B + '/resources/access/#project'); await q.wait_for_selector('.quads'); await q.screenshot(path=f'{SH}/d-hub.png')
    ok('hub: four areas', [x.strip() for x in await q.eval_on_selector_all('.quads b', 'a => a.map(x => x.textContent)')] == ['Client', 'Consultant', 'Contracting Agency', 'Supplier / Vendor'])
    await q.click('a[href="#project-client"]'); await q.wait_for_selector('form[data-si=pclient]'); await q.screenshot(path=f'{SH}/d-gate.png')
    # passkey separation
    await signin(q, 'project-client', 'pclient', 'cl@client.com', codes['client'])
    ok('a Client Resources code does not open Project Resources · Client', await q.locator('form[data-si=pclient] [data-err]:not([hidden])').count() == 1)
    await signin(q, 'project-supplier', 'psupp', 'pc@client.com', codes['pclient'])
    ok('a Project · Client code does not open Project · Supplier / Vendor', await q.locator('form[data-si=psupp] [data-err]:not([hidden])').count() == 1)
    await signin(q, 'client', 'client', 'pc@client.com', codes['pclient'])
    ok('a Project · Client code does not open Client Resources', await q.locator('form[data-si=client] [data-err]:not([hidden])').count() == 1)
    await signin(q, 'project-client', 'pclient', 'pc@client.com', codes['pclient'])
    txt = await q.inner_text('.items') if await q.locator('.items').count() else ''
    heads = await q.eval_on_selector_all('.items li.grp h2', 'a => a.map(x => x.textContent)')
    ok('Project · Client: four groups (Forms after Design Delivery) and thirteen documents', heads == ['Design Delivery', 'Forms', 'Policy Statements', 'Policy Forms'] and await q.locator('.items li:not(.grp)').count() == 13, (heads, txt))
    await q.screenshot(path=f'{SH}/d-client-list.png', full_page=True)
    st = await q.evaluate("fetch('/api/resources.php?a=state',{credentials:'same-origin'}).then(r=>r.json())")
    ok('state lists only the documents of the signed-in area', set(st['docs']) == {'dd-revision', 'dd-samples-a', 'dd-samples-d', 'dd-variation', 'dd-revision-forms', 'dd-samples-a-forms', 'dd-samples-d-forms', 'dd-variation-forms', 'ethics', 'sustain', 'supplier', 'sustain-forms', 'supplier-forms'}, list(st['docs']))
    # a sheet of another area's document is refused
    r = await q.evaluate("fetch('/api/resources.php?a=page&g=client&d=capability&p=1',{credentials:'same-origin'}).then(r=>r.status)")
    ok('a Client Resources sheet is refused to a Project · Client session', r == 401, r)
    # web view: no cover, no quote page, no back page
    await q.click('a[href="#project-client-dd-variation"]'); await q.wait_for_selector('.dv img')
    srcs = await q.eval_on_selector_all('.dv img', 'a => a.map(x => x.getAttribute("src"))')
    nums = [int(re.search(r'p=(\d+)', s).group(1)) for s in srcs]
    ok('VOL II web view starts at page 3 and ends at page 43 (cover, quote, back page in the PDF only)', nums[0] == 3 and nums[-1] == 43 and len(nums) == 41, nums[:3] + nums[-2:])
    await q.wait_for_timeout(800); await q.screenshot(path=f'{SH}/d-doc-variation.png')
    async with q.expect_download() as dl: await q.click('.dbar [data-dl]')
    d = await dl.value; ok('VOL II downloads as its PDF', d.suggested_filename == 'CA-DD-VOL-II-Construction-Phase-Variation-and-Specification-Control.pdf', d.suggested_filename)
    # the forms of VOL I on their own: every sheet shown, its own download
    await q.goto(B + '/resources/access/#project-client-dd-revision-forms'); await q.wait_for_selector('.dv img')
    nums = [int(re.search(r'p=(\d+)', s).group(1)) for s in await q.eval_on_selector_all('.dv img', 'a => a.map(x => x.getAttribute("src"))')]
    ok('VOL I forms: thirteen sheets, all shown', nums == list(range(1, 14)), nums)
    async with q.expect_download() as dl: await q.click('.dbar [data-dl]')
    d = await dl.value; ok('VOL I forms download as their own PDF', d.suggested_filename == 'CA-DD-VOL-I-Design-Revision-and-Specification-Register-Forms.pdf', d.suggested_filename)
    import pymupdf; fp = await d.path(); fd = pymupdf.open(fp)
    ok('the forms PDF keeps its fillable fields (996)', sum(len(list(pg.widgets())) for pg in fd) == 996 and len(fd) == 13)
    await q.wait_for_timeout(500); await q.screenshot(path=f'{SH}/d-doc-forms.png')
    # samples abridged: no quote page in that document, so only cover and back page are left out
    await q.goto(B + '/resources/access/#project-client-dd-samples-a'); await q.wait_for_selector('.dv img')
    nums = [int(re.search(r'p=(\d+)', s).group(1)) for s in await q.eval_on_selector_all('.dv img', 'a => a.map(x => x.getAttribute("src"))')]
    ok('VOL IIIA web view starts at its preface (page 2)', nums[0] == 2 and nums[-1] == 29, nums[:2])
    # the Ethical Framework's index links, drawn over its sheet
    await q.goto(B + '/resources/access/#project-client-ethics'); await q.wait_for_selector('.dv img')
    hrefs = await q.eval_on_selector_all('.pgl a', 'a => a.map(x => x.getAttribute("href"))')
    ok('Ethical Framework sheet 12: four index links through the sign-in', hrefs == ['#doc-sustain', '#doc-sustain-forms', '#doc-supplier', '#doc-supplier-forms'], hrefs)
    await q.eval_on_selector('.pgl', 'e => e.scrollIntoView()'); await q.wait_for_timeout(600); await q.screenshot(path=f'{SH}/d-ef-index-sheet.png')
    await q.click('.pgl a[href="#doc-sustain"]'); await q.wait_for_timeout(700)
    ok('signed in: an index link opens the document in the same area', await q.evaluate('location.hash') == '#project-client-sustain', await q.evaluate('location.hash'))
    await q.wait_for_selector('.dv img'); await q.wait_for_timeout(500); await q.screenshot(path=f'{SH}/d-doc-sustain.png')
    hrefs = await q.eval_on_selector_all('.pgl a', 'a => a.map(x => x.getAttribute("href"))')
    ok('VOL IIA: only the Ethical Framework is linked, in both index tables', hrefs == ['#doc-ethics', '#doc-ethics'], hrefs)
    srcs = await q.eval_on_selector_all('.dv img', 'a => a.map(x => x.getAttribute("src"))'); nums = [int(re.search(r'p=(\d+)', s).group(1)) for s in srcs]
    ok('VOL IIA (final, 36 pages): web view shows pages 3 to 35', nums[0] == 3 and nums[-1] == 35 and len(nums) == 33, nums[:2] + nums[-2:])
    await q.goto(B + '/resources/access/#project-client-supplier'); await q.wait_for_selector('.dv img')
    nums = [int(re.search(r'p=(\d+)', s).group(1)) for s in await q.eval_on_selector_all('.dv img', 'a => a.map(x => x.getAttribute("src"))')]
    hrefs = await q.eval_on_selector_all('.pgl a', 'a => a.map(x => x.getAttribute("href"))')
    ok('VOL IIIA (final, 43 pages): pages 3 to 42, four index links', nums[0] == 3 and nums[-1] == 42 and hrefs == ['#doc-ethics', '#doc-sustain', '#doc-sustain-forms', '#doc-supplier-forms'], (nums[:1], nums[-1:], hrefs))

    # a public visitor follows an index link from the public Ethical Framework page
    c3 = await b.new_context(viewport={'width': 1440, 'height': 900}); v = await c3.new_page(); watch(v)
    await v.goto(B + '/resources/ethical-framework/'); await v.wait_for_timeout(400)
    links = await v.eval_on_selector_all('.pol-ix a.gw', 'a => a.map(x => x.getAttribute("href"))')
    ok('public page: index links go through the sign-in', links == ['/resources/access/#doc-sustain', '/resources/access/#doc-sustain-forms', '/resources/access/#doc-supplier', '/resources/access/#doc-supplier-forms'], links)
    await v.goto(B + '/resources/sustainability-framework/'); await v.wait_for_timeout(400)
    links = await v.eval_on_selector_all('.pol-ix a', 'a => a.map(x => x.getAttribute("href"))')
    ok('Sustainability Framework page: one document index (Related studio documents left out), only the Ethical Framework linked, its own row marked', links == ['/resources/ethical-framework/'] and await v.locator('.pol-this').count() == 1 and 'Related studio documents' not in await v.inner_text('main'), links)
    ok('Sustainability Framework page: Sections 13.0 to 15.0 of the issued statement', all([await v.locator(f'#section-{n}').count() == 1 for n in (13, 14, 15)]))
    await v.goto(B + '/resources/ethical-framework/'); await v.wait_for_timeout(400)
    await v.click('a.gw[href$="#doc-supplier"]'); await v.wait_for_selector('.quads')
    ok('public visitor: the link lands on Project Resources with the notice', await v.evaluate('location.hash') == '#project' and await v.locator('.gwn').count() == 1)
    await v.screenshot(path=f'{SH}/d-gateway.png')
    await v.click('a[href="#project-supplier"]'); await signin(v, 'project-supplier', 'psupp', 'ps@vendor.com', codes['psupp'])
    await v.wait_for_timeout(700)
    ok('after signing in, the document asked for opens', await v.evaluate('location.hash') == '#project-supplier-supplier', await v.evaluate('location.hash'))
    txt = await v.inner_text('.items') if await v.locator('.items').count() else ''
    await v.goto(B + '/resources/access/#project-supplier'); await v.wait_for_selector('.items')
    ok('Supplier / Vendor: two design delivery volumes and their forms (no VOL I, no VOL II)', await v.locator('.items li:not(.grp)').count() == 9 and 'Design Revision' not in await v.inner_text('.items') and 'Construction Phase' not in await v.inner_text('.items'))
    await v.screenshot(path=f'{SH}/d-supplier-list.png', full_page=True)
    ok('no script errors (the 401s are the wrong-code attempts above)', not [e for e in errs if 'favicon' not in e and '401' not in e], errs[:5])
    await b.close()

    # phones
    b = await pw.chromium.launch(executable_path=CH)
    m = await b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, device_scale_factor=2); q = await m.new_page()
    await q.goto(B + '/resources/'); await q.wait_for_timeout(500); await q.screenshot(path=f'{SH}/m-landing.png', full_page=True)
    await q.goto(B + '/resources/access/#project'); await q.wait_for_selector('.quads'); await q.screenshot(path=f'{SH}/m-hub.png', full_page=True)
    await signin(q, 'project-contracting-agency', 'pcontr', 'pk@contractor.com', codes['pcontr'])
    await q.wait_for_selector('.items'); await q.screenshot(path=f'{SH}/m-contractor-list.png', full_page=True)
    await q.goto(B + '/resources/access/#project-contracting-agency-dd-samples-d'); await q.wait_for_selector('.dv img'); await q.wait_for_timeout(700); await q.screenshot(path=f'{SH}/m-doc.png')
    await b.close()

async def main():
    async with async_playwright() as pw: await run(pw)
    print(f'{sum(res)} of {len(res)} passed')
asyncio.run(main())
