import asyncio, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from run import handler, INIT, SITE, CHROME
from playwright.async_api import async_playwright
JS = """() => { const dd = [...document.querySelectorAll('dl.credits dd')].pop(); const w = document.createTreeWalker(dd, NodeFilter.SHOW_TEXT); const out = [];
  let n; while ((n = w.nextNode())) { if (!n.parentElement.offsetParent && getComputedStyle(n.parentElement).display === 'none') continue; if (n.parentElement.closest('.crm') && getComputedStyle(n.parentElement.closest('.crm')).display === 'none') continue;
    for (let i = 0; i < n.length; i++) { const r = document.createRange(); r.setStart(n, i); r.setEnd(n, i + 1); const b = r.getBoundingClientRect(); if (b.width || b.height) out.push([n.data[i], +b.x.toFixed(3), +b.y.toFixed(2)]); } } return out; }"""
async def main(slug):
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path=CHROME); res = {}
        for root in ['final-site', 'cred-site']:
            cx = await b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=2)
            await cx.add_init_script(INIT.replace('window.__capR', '0.1')); await cx.route('**/*', handler(root))
            p = await cx.new_page(); await p.goto(SITE + '/work/' + slug + '/'); await p.wait_for_timeout(2500)
            await p.locator('dl.credits').first.scroll_into_view_if_needed(); await p.wait_for_timeout(800)
            res[root] = await p.evaluate(JS); await cx.close()
        await b.close()
    a, c = res['final-site'], res['cred-site']
    print(slug, 'chars', len(a), len(c), 'same text', ''.join(x[0] for x in a) == ''.join(x[0] for x in c))
    if len(a) == len(c):
        dx = [abs(x[1] - y[1]) for x, y in zip(a, c)]; dy = [abs(x[2] - y[2]) for x, y in zip(a, c)]
        print('  max x shift %.3f px, max y shift %.3f px' % (max(dx), max(dy)))
        worst = sorted(range(len(dx)), key=lambda i: -dx[i])[:5]; print('  worst at', [(a[i][0], a[i][1], c[i][1]) for i in worst])
asyncio.run(main(sys.argv[1]))
