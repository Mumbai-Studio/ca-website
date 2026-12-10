import asyncio, sys, os, json, collections
sys.path.insert(0, os.path.dirname(__file__))
from run import handler, INIT, SITE, CHROME
from playwright.async_api import async_playwright
async def main(root, a, b_):
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path=CHROME, args=['--autoplay-policy=no-user-gesture-required'])
        cx = await b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
        await cx.add_init_script(INIT.replace('window.__capR', '0.5')); await cx.route('**/*', handler(root))
        p = await cx.new_page(); await p.goto(SITE + '/'); await p.wait_for_timeout(a * 1000)
        await b.start_tracing(page=p, categories=['blink.animations', 'devtools.timeline', 'disabled-by-default-devtools.timeline', 'cc', 'viz'])
        await p.wait_for_timeout((b_ - a) * 1000)
        data = json.loads(await b.stop_tracing()); await b.close()
    ev = data['traceEvents'] if isinstance(data, dict) else data
    anims = collections.defaultdict(list)
    for e in ev:
        if e.get('cat', '').find('blink.animations') >= 0 and e.get('ph') in ('b', 'n', 'e'):
            d = (e.get('args') or {}).get('data') or {}
            anims[e.get('id2', {}).get('local') or e.get('id')].append((e.get('name'), e.get('ph'), d))
    for k, v in anims.items():
        names = [x[2].get('name') for x in v if x[2].get('name')]
        fails = [x[2].get('compositeFailed') for x in v if 'compositeFailed' in x[2]]
        unsup = [x[2].get('unsupportedProperties') for x in v if x[2].get('unsupportedProperties')]
        nodes = [x[2].get('nodeName') for x in v if x[2].get('nodeName')]
        print(k, names[:1], nodes[:1], 'compositeFailed:', fails[:2], unsup[:1])
        if fails and any(fails): print('   detail:', v[:3])
    longf = [e for e in ev if e.get('name') in ('Paint', 'RasterTask', 'Layout', 'UpdateLayoutTree') and e.get('dur', 0) > 8000]
    c = collections.Counter(e['name'] for e in longf); print('slow tasks >8ms:', dict(c)); [print('   ', e['name'], round(e['dur']/1000,1), 'ms at', round(e['ts']/1e6,2), (e.get('args') or {}).get('beginData', {}) ) for e in longf]
asyncio.run(main(sys.argv[1], float(sys.argv[2]), float(sys.argv[3])))
