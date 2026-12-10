import asyncio, sys, os, base64, subprocess, time
sys.path.insert(0, os.path.dirname(__file__))
from run import handler, INIT, SITE, CHROME
from playwright.async_api import async_playwright
async def main(root, cap, outdir, secs, dpr=2):
    os.makedirs(outdir, exist_ok=True); frames = []
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path=CHROME, args=['--autoplay-policy=no-user-gesture-required', '--force-device-scale-factor=%d' % dpr])
        cx = await b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=dpr, is_mobile=True, has_touch=True)
        await cx.add_init_script(INIT.replace('window.__capR', str(cap))); await cx.route('**/*', handler(root))
        await cx.add_init_script("window.__cl=[];new MutationObserver(()=>{const h=document.querySelector('.hero');if(!h)return;const c=h.className;if(!window.__cl.length||window.__cl[window.__cl.length-1][1]!==c)window.__cl.push([Date.now()/1000,c])}).observe(document,{attributes:true,subtree:true,attributeFilter:['class']})")
        p = await cx.new_page(); cdp = await cx.new_cdp_session(p)
        async def on(f):
            frames.append((f['metadata']['timestamp'], f['data']))
            try: await cdp.send('Page.screencastFrameAck', {'sessionId': f['sessionId']})
            except Exception: pass
        cdp.on('Page.screencastFrame', lambda f: asyncio.ensure_future(on(f)))
        await cdp.send('Page.startScreencast', {'format': 'jpeg', 'quality': 82, 'maxWidth': 390 * dpr, 'maxHeight': 844 * dpr, 'everyNthFrame': 1})
        await p.goto(SITE + '/'); await p.wait_for_timeout(secs * 1000)
        await cdp.send('Page.stopScreencast'); cl = await p.evaluate('window.__cl'); await b.close()
        import json; json.dump(cl, open(os.path.join(outdir, 'classes.json'), 'w'))
    frames.sort(); t0 = frames[0][0]; lst = []
    for i, (t, d) in enumerate(frames):
        fn = os.path.join(outdir, 'f%05d.jpg' % i); open(fn, 'wb').write(base64.b64decode(d)); lst.append((fn, t))
    with open(os.path.join(outdir, 'list.txt'), 'w') as fh:
        for (fn, t), nxt in zip(lst, lst[1:] + [(None, lst[-1][1] + 1 / 30)]):
            fh.write(f"file '{fn}'\nduration {max(0.001, nxt[1] - t):.4f}\n")
        fh.write(f"file '{lst[-1][0]}'\n")
    import json; json.dump([t for _, t in lst], open(os.path.join(outdir, 'times.json'), 'w'))
    d = [b - a for (_, a), (_, b) in zip(lst, lst[1:])]
    print('frames', len(lst), 'span %.1fs' % (lst[-1][1] - t0), 'fps %.1f' % (len(lst) / (lst[-1][1] - t0)), 'gaps>50ms', sum(x > .05 for x in d), 'gaps>100ms', sum(x > .1 for x in d))
if __name__ == '__main__':
    asyncio.run(main(sys.argv[1], float(sys.argv[2]), sys.argv[3], float(sys.argv[4])))
