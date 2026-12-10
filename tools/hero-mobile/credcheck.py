import asyncio, sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from run import handler, INIT, SITE, CHROME
from playwright.async_api import async_playwright
from PIL import Image, ImageChops
SLUGS = ['cascadia', 'iconic-mosque', 'sandy-hook-memorial', 'the-souk', 'house-of-cantilevers']
async def shot(b, root, slug, w, h, mobile, out):
    cx = await b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=mobile, has_touch=mobile)
    await cx.add_init_script(INIT.replace('window.__capR', '0.1')); await cx.route('**/*', handler(root))
    p = await cx.new_page(); await p.goto(SITE + '/work/' + slug + '/'); await p.wait_for_timeout(3000)
    el = p.locator('dl.credits').first; await el.scroll_into_view_if_needed(); await p.wait_for_timeout(1500)
    info = await p.evaluate("""() => { const d = document.querySelector('dl.credits'); const dds = [...d.querySelectorAll('dd')];
      return { text: d.innerText, h: Math.round(d.getBoundingClientRect().height), html: dds.map(x => x.innerHTML) }; }""")
    await el.screenshot(path=out, animations='disabled'); await cx.close(); return info
async def main():
    res = {}
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path=CHROME)
        for slug in SLUGS:
            for mode, (w, h, m) in {'phone': (390, 844, True), 'desktop': (1440, 900, False)}.items():
                for tag, root in [('before', os.environ.get('OLDROOT','final-site')), ('after', os.environ.get('NEWROOT','cred-site'))]:
                    res[(slug, mode, tag)] = await shot(b, root, slug, w, h, m, f'credrev/{slug}-{mode}-{tag}.png')
        await b.close()
    filehtml = {}
    import re
    for slug in SLUGS:
        s = open(os.environ.get('NEWROOT','cred-site') + f'/work/{slug}/index.html', encoding='utf-8').read(); blk = s[s.find('<dl class="credits"'):]
        filehtml[slug] = re.findall(r'<dd>(.*?)</dd>', blk[:blk.find('</dl>')], re.S)
    for slug in SLUGS:
        a, b_ = res[(slug, 'desktop', 'before')], res[(slug, 'desktop', 'after')]
        d = ImageChops.difference(Image.open(f'credrev/{slug}-desktop-before.png').convert('RGB'), Image.open(f'credrev/{slug}-desktop-after.png').convert('RGB')).getbbox()
        pa, pb = res[(slug, 'phone', 'before')], res[(slug, 'phone', 'after')]
        same_dom = res[(slug, 'phone', 'after')]['html'] == filehtml[slug]
        print(f'{slug}: desktop text same={a["text"] == b_["text"]} height {a["h"]}->{b_["h"]} pixels identical={d is None} | phone height {pa["h"]}->{pb["h"]} | page file matches script output={same_dom}')
    print('--- phone text after (cascadia):'); print(res[('cascadia', 'phone', 'after')]['text'])
asyncio.run(main())
