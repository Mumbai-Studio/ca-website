#!/usr/bin/env python3
"""Live patch 2026-12-23-sectors2, on top of 2026-12-17-project3 (the live version on 23 December 2026).

From Mujib's review of 23 December 2026 (drafts 1 to 4 of "Cultural Assets sector: draft for review"):
  1. A new sector under Expertise, "Cultural and Historical Assets" (/expertise/cultural-and-historical-assets/), placed above
     Real Estate Developments, which stays last. Introduction as he wrote it ("The Studio approaches ..."), statement "Extending
     the significance of each place", projects Urnes Stave Heritage Center and Musi River Regeneration. No perspectives or press
     yet, so the page shows only the sections it has (a guard in the template and in the Markdown copy; the six existing
     sectors all have both, so they are untouched).
  2. Its thumbnail for the time being: the map from historical_Assets.pdf (23 December), cropped 3:2 on the dashed circle, as
     img/sectors/cultural-and-historical-assets (1500 and 800 wide). The January picture gets new
     file names (browsers cache pictures).
  3. "Real Estate and Developers" is shown as "Real Estate Developments". Its address, search title and description stay.
  4. Responsibility Matrix (Project Resources · Client and · Consultant): the section "Cultural Assets" is shown as "Cultural
     and Historical Assets". Internal keys stay (c, pclient2c, pcons2c, rm-cua-arid), so second keys already issued keep working.

Nothing else changes. Every page that runs the site's scripts gets the new loader address; a page whose render changes gets only
those changes, carried onto the live file (tools/patches/sectors1/render.py, the rules that reproduce the live pages).

Usage: make_patch_sectors2.py <live origin site> <project3 patch folder> <thumbnail folder> <pictures folder (repo public/)> <out dir>"""
import sys, os, re, json, hashlib, shutil, html as H
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'sectors1'))
from render import render, normalize, sizes_of, carry, carry_lines
import render as RM
# render timing, not content: a slide's shown/done flags and an image's size once it has loaded. Two renders of the same page can
# differ in these, so they are left out of the comparison (and of the placing of changes); the live file keeps its own.
VOL = re.compile(r' data-shown="[^"]*"| data-done="[^"]*"| width="\d+" height="\d+"')
_key = RM.key; RM.key = lambda t: VOL.sub('', _key(t))
base, p3, thumbs, pub, out = sys.argv[1:6]
NAME, TODAY, TODAY_T, SITE = '2026-12-23-sectors2', '2026-12-23', '23 December 2026', 'https://collaborativearchitecture.com'
full = os.path.join(out, 'full'); shutil.rmtree(out, ignore_errors=True); shutil.copytree(base, full)
rd = lambda p: open(os.path.join(full, p), encoding='utf-8', newline='').read()
def wr(p, t):
    q = os.path.join(full, p); os.makedirs(os.path.dirname(q), exist_ok=True); open(q, 'w', encoding='utf-8', newline='').write(t)
h12 = lambda t: hashlib.sha256(t.encode('utf-8')).hexdigest()[:12]
def sub(t, a, b, n=1, what=''):
    c = t.count(a)
    if c != n: raise SystemExit(f'{what}: expected {n} of {a[:120]!r}, found {c}')
    return t.replace(a, b)
def asset(prefix, ext):
    f = [x for x in os.listdir(os.path.join(full, 'assets')) if x.startswith(prefix) and x.endswith(ext)]
    assert len(f) == 1, (prefix, f); return 'assets/' + f[0]
OLD = {k: asset(k + '.', '.js') for k in ['site-3', 'site-6', 'site-7', 'sizes', 'load', 'resources-access']}
for k, v in OLD.items(): assert h12(rd(v)) == v.split('.')[-2], ('the live file is not the one its name says', v)
NEW = {}

# ---------------------------------------------------------------- content (site-3) ---------------------------------------------------
SX = 'cultural-and-historical-assets'
SECTOR = {"k": SX, "n": "Cultural and Historical Assets", "stmt": "Extending the significance of each place", "img": "img/sectors/" + SX,
          "lede": "The Studio approaches culturally significant, historically layered, and archaeologically sensitive sites through research-led "
                  "conservation and sensitive contemporary intervention. Working across archaeological landscapes and historic settlements, the "
                  "practice seeks to balance preservation with contextual development, ensuring that new interventions respect and extend the "
                  "historical, material, and cultural significance of each place.",
          "title": "Cultural and historical assets and heritage conservation",
          "desc": "Research-led conservation and sensitive intervention for historic sites by Collaborative Architecture: Urnes Stave Heritage "
                  "Center and Musi River Regeneration.",
          "items": ["urnes-stave-heritage-center", "musi-eco-corridor"], "persp": [], "press": [], "jump": ["projects"], "quote": None, "cards": {}}
assert len(SECTOR['title']) <= 60 and 144 <= len(SECTOR['desc']) <= 159, (len(SECTOR['title']), len(SECTOR['desc']))
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':'))
s3 = rd(OLD['site-3'])
s3 = sub(s3, ',{"k":"real-estate-and-developers","n":"Real Estate and Developers",', ',' + J(SECTOR) + ',{"k":"real-estate-and-developers","n":"Real Estate Developments",', 1, 'sector and rename')
m = re.search(r'C\.sectors=(\[.*?\]);C\.studioFigures=', s3, re.S); SXS = json.loads(m.group(1))
assert [x['k'] for x in SXS] == ['workplace-and-research', 'residential', 'civic-and-cultural', 'hospitality', 'educational', SX, 'real-estate-and-developers']
for k in SECTOR['items']: assert ('slug:"' + k + '"') in s3 or k in rd(asset('data-ca-data-j.', '.js')), k
NEW['site-3'] = f'assets/site-3.{h12(s3)}.js'; wr(NEW['site-3'], s3)

# ---------------------------------------------------------------- the Markdown copy (site-6) -----------------------------------------
s6 = rd(OLD['site-6'])
s6 = sub(s6, '`## Perspectives\\n\\n`+e.persp.map(([a,n])=>`### ${g(a)}\\n\\n${g(n)}`).join(`\\n\\n`),',
         'e.persp.length?`## Perspectives\\n\\n`+e.persp.map(([a,n])=>`### ${g(a)}\\n\\n${g(n)}`).join(`\\n\\n`):"",', 1, 'md perspectives')
s6 = sub(s6, '`## In the press\\n\\n`+e.press.map(',
         'e.press.length?`## In the press\\n\\n`+e.press.map(', 1, 'md press 1')
s6 = sub(s6, ':""}`).join(`\\n`),`Page: ${c(k("x-"+e.k))}`].filter(Boolean)',
         ':""}`).join(`\\n`):"",`Page: ${c(k("x-"+e.k))}`].filter(Boolean)', 1, 'md press 2')
NEW['site-6'] = f'assets/site-6.{h12(s6)}.js'; wr(NEW['site-6'], s6)

# ---------------------------------------------------------------- the sector page (site-7) -------------------------------------------
s7 = rd(OLD['site-7'])
PE = '<section class="wrap sx" id="sx-perspectives" data-tone="light"><h2 class="mono sx-l">Perspectives</h2><div class="sx-qa">${x.persp.map(([h,t])=>`<div><h3 class="hd">${p(h)}</h3><p>${de(t)}</p></div>`).join("")}</div></section>'
PR = '<section class="wrap sx" id="sx-press" data-tone="light"><h2 class="mono sx-l">In the press</h2><div class="sx-pr">${x.press.map(sxP).join("")}</div></section>'
s7 = sub(s7, PE, '${x.persp.length?`' + PE + '`:""}', 1, 'page perspectives')
s7 = sub(s7, PR, '${x.press.length?`' + PR + '`:""}', 1, 'page press')
NEW['site-7'] = f'assets/site-7.{h12(s7)}.js'; wr(NEW['site-7'], s7)

# ---------------------------------------------------------------- the thumbnail ------------------------------------------------------
from PIL import Image
# the full picture, the reduced card/hover copy (-800) and the loader's width variant (-w800, one per width in the size list)
PICS = {f'img/sectors/{SX}.webp': (1500, 1000), f'img/sectors/{SX}-800.webp': (800, 533), f'img/sectors/{SX}-w800.webp': (800, 533)}
for p, wh in PICS.items():
    src = os.path.join(thumbs, os.path.basename(p)); assert Image.open(src).size == wh, (p, Image.open(src).size)
    os.makedirs(os.path.dirname(os.path.join(full, p)), exist_ok=True); shutil.copyfile(src, os.path.join(full, p))
sz = rd(OLD['sizes']); assert f'"img/sectors/{SX}.webp"' not in sz
sz = sub(sz, 'window.CA_SIZES={', 'window.CA_SIZES={' + f'"img/sectors/{SX}.webp":[1500,1000,[800],{{}}],', 1, 'sizes')
NEW['sizes'] = f'assets/sizes.{h12(sz)}.js'; wr(NEW['sizes'], sz)
for w in [800]: assert os.path.isfile(os.path.join(full, f'img/sectors/{SX}-w{w}.webp')), w   # every width the size list names

# ---------------------------------------------------------------- the loader and every page ------------------------------------------
load = rd(OLD['load'])
for k in ['site-3', 'site-6', 'site-7', 'sizes']: load = sub(load, '/' + OLD[k], '/' + NEW[k], 1, 'load ' + k)
NEW['load'] = f'assets/load.{h12(load)}.js'; wr(NEW['load'], load)

# ---------------------------------------------------------------- Responsibility Matrix: the section's name -----------------------------
ra = rd(OLD['resources-access'])
ra = sub(ra, '{"s":"c","n":"Cultural Assets","d":[{"id":"rm-cua-arid","t":"Cultural Assets",',
         '{"s":"c","n":"Cultural and Historical Assets","d":[{"id":"rm-cua-arid","t":"Cultural and Historical Assets",', 1, 'access list')
ra = sub(ra, 'Hospitality, Educational or Cultural Assets. A key for one section', 'Hospitality, Educational or Cultural and Historical Assets. A key for one section', 1, 'access note')
ra = sub(ra, 'Workspace, Hospitality, Educational, Cultural Assets), each opened', 'Workspace, Hospitality, Educational, Cultural and Historical Assets), each opened', 1, 'access comment')
assert 'Cultural Assets' not in ra.replace('Cultural and Historical Assets', ''), 'a third mention in the access script'
NEW['resources-access'] = f'assets/resources-access.{h12(ra)}.js'; wr(NEW['resources-access'], ra)
php = rd('api/resources.php')
php = sub(php, "Responsibility Matrix · Cultural Assets'", "Responsibility Matrix · Cultural and Historical Assets'", 2, 'php areas')
php = sub(php, "'c' => 'Cultural Assets'];", "'c' => 'Cultural and Historical Assets'];", 1, 'php sections')
assert 'Cultural Assets' not in php; wr('api/resources.php', php)
man_src = os.path.join(p3, 'private', '_private', 'resources', 'docs', 'manifest.json')
man = open(man_src, encoding='utf-8', newline='').read()
man = sub(man, '"Responsibility Matrix: Cultural Assets (Architecture + Interiors)"', '"Responsibility Matrix: Cultural and Historical Assets (Architecture + Interiors)"', 1, 'manifest')
json.loads(man); MAN = os.path.join(out, 'private', '_private', 'resources', 'docs', 'manifest.json')
os.makedirs(os.path.dirname(MAN), exist_ok=True); open(MAN, 'w', encoding='utf-8', newline='').write(man)

for k in OLD: os.remove(os.path.join(full, OLD[k]))
swapped = []
for d, _, fs in os.walk(full):
    for f in fs:
        if not f.endswith('.html'): continue
        p = os.path.relpath(os.path.join(d, f), full).replace(os.sep, '/'); t = rd(p); t0 = t
        for k in ['load', 'resources-access']:
            if '/' + OLD[k] in t: t = sub(t, '/' + OLD[k], '/' + NEW[k], 1, p)
        if t != t0: wr(p, t); swapped.append(p)
for k in OLD: assert not any(OLD[k] in open(os.path.join(dp, f), encoding='utf-8', errors='replace').read()
                             for dp, _, fs in os.walk(full) for f in fs if f.endswith(('.html', '.js', '.css', '.php'))), ('still referenced', OLD[k])
print('stage 1:', len(swapped), 'pages repointed'); [print('  ', OLD[k], '->', NEW[k]) for k in OLD]

# ================================================================ stage 2: the pages ====================================================
NEWP = ['/expertise/' + SX + '/']
pf = lambda root, p: os.path.join(root, p.lstrip('/'), 'index.html')
PAGES = sorted('/' + os.path.dirname(p).strip('.') + ('/' if os.path.dirname(p) else '') for p in swapped if p.endswith('index.html') and '/' + NEW['load'] in rd(p))
PAGES = sorted(set(re.sub(r'^//', '/', x) for x in PAGES))
print(len(PAGES), 'pages to compare')
old, e1 = render(base, PAGES, [pub], feeds=True)
new, e2 = render(full, PAGES + NEWP, [pub], feeds=True)
assert not e1 and not e2, (e1[:3], e2[:3])
So, Sn = sizes_of(base), sizes_of(full)
def as_new(t):
    for k in OLD: t = t.replace('/' + OLD[k], '/' + NEW[k])
    return t
rep = {'changed': {}, 'new': {}, 'text': {}}
for p in PAGES:
    o, n = as_new(normalize(old[p], So)), normalize(new[p], Sn)
    if o == n: continue
    if VOL.sub('', o) == VOL.sub('', n): continue
    t, r = carry(rd(pf('', p).lstrip('/')), o, n)
    for s in re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', t, re.S): json.loads(s)
    wr(pf('', p).lstrip('/'), t); rep['changed'][p] = r
for p in NEWP:
    t = normalize(new[p], Sn)
    def wh800(m):   # a reduced (-800) picture is recorded at its real size, as on the live pages (Wrap-3's card: 800 x 599)
        k = m.group(1) + '.webp'; W, Hh = Sn[k]; return f'src="/{m.group(1)}-800.webp" width="800" height="{round(800 * Hh / W)}"'
    t = re.sub(r'src="/(img/[^"]+?)-800\.webp" width="16" height="9"', wh800, t)
    bad = [x for x in ['data-shown="x"', 'visibility: hidden', 'data-fb=', 'data-nw=', '127.0.0.1'] if x in t]
    assert not bad, (p, bad)
    for s in re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', t, re.S): json.loads(s)
    assert f'<link rel="canonical" href="{SITE}{p}">' in t, p
    wr(pf('', p).lstrip('/'), t); rep['new'][p] = {'title': H.unescape(re.search(r'<title>(.*?)</title>', t).group(1)), 'bytes': len(t)}

FO, FN = old['__feeds__'], new['__feeds__']
def text(rel, o, n):
    live_p = os.path.join(full, rel)
    if o == n: return
    if o is None:
        assert rel == f'expertise/{SX}/index.md', ('a search file the live site does not have', rel)
        wr(rel, n); rep['text'][rel] = 'new'; return
    if not os.path.exists(live_p): rep['text'][rel] = 'not on the live site, left out'; return
    live = rd(rel)
    wr(rel, n if live == o else carry_lines(live, o, n)); rep['text'][rel] = 'replaced' if live == o else 'carried'
for rel in sorted(FN['md']): text(rel, FO['md'].get(rel), FN['md'][rel])
NEWURL = [l for l in FN['files']['sitemap.xml'].split('\n') if f'<loc>{SITE}/expertise/{SX}/</loc>' in l]; assert len(NEWURL) == 1
for rel in sorted(FN['files']):
    if rel == 'sitemap.xml':   # the live sitemap's dates were set by earlier patches: the new page's line goes in by hand
        t = rd(rel); RE = f'<url><loc>{SITE}/expertise/real-estate-and-developers/</loc>'; assert t.count(RE) == 1 and SX not in t
        wr(rel, t.replace(RE, NEWURL[0] + '\n' + RE)); rep['text'][rel] = 'new page added'; continue
    text(rel, as_new(FO['files'].get(rel)) if FO['files'].get(rel) is not None else None, FN['files'][rel])
sm = rd('sitemap.xml')
for p in sorted(set(rep['changed']) | set(NEWP)):
    sm, n = re.subn(r'(<url><loc>' + re.escape(SITE + p) + r'</loc><lastmod>)[0-9-]+(</lastmod>)', r'\g<1>' + TODAY + r'\2', sm)
    assert n == 1 or p not in NEWP, p
wr('sitemap.xml', sm)
for f in ['llms.txt', 'llms-full.txt']:
    t = rd(f); m = re.findall(r'Last updated: \d+ \w+ 2026', t); assert len(m) == 1, (f, m)
    wr(f, t.replace(m[0], 'Last updated: ' + TODAY_T))
wr('version.txt', 'Collaborative Architecture website\nversion ' + NAME + '\npatch on top of 2026-12-17-project3 (Expertise: the sector '
   '"Cultural and Historical Assets" with Urnes Stave Heritage Center and Musi River Regeneration, above "Real Estate Developments", '
   'renamed from "Real Estate and Developers"; the Responsibility Matrix section of the same name in Project Resources)\n')

SI = 'width="16" height="9"'   # the local render's stand-in size: no page may gain one (three live sector pages carry some from November)
for d, _, fs in os.walk(full):
    for f in fs:
        if f.endswith('.html'):
            rel = os.path.relpath(os.path.join(d, f), full); b0 = os.path.join(base, rel)
            assert rd(rel).count(SI) <= (open(b0, encoding='utf-8').read().count(SI) if os.path.isfile(b0) else 0), rel
# ---------------------------------------------------------------- the upload folder ----------------------------------------------------
up = os.path.join(out, 'upload')
hs = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest()
files = []
for d, _, fs in os.walk(full):
    for f in fs:
        rel = os.path.relpath(os.path.join(d, f), full).replace(os.sep, '/'); b = os.path.join(base, rel)
        if not os.path.isfile(b) or hs(b) != hs(os.path.join(d, f)): files.append(rel)
for rel in files:
    os.makedirs(os.path.dirname(os.path.join(up, rel)), exist_ok=True); shutil.copyfile(os.path.join(full, rel), os.path.join(up, rel))
dele = [OLD[k] for k in OLD]
open(os.path.join(out, 'DELETE.txt'), 'w', newline='\r\n').write('\n'.join(dele) + '\n')
urls = sorted({SITE + p for p in list(rep['changed']) + NEWP} | {SITE + '/llms.txt', SITE + '/sitemap.xml'})
open(os.path.join(out, 'indexnow-urls.txt'), 'w', newline='\n').write('\n'.join(urls) + '\n')
json.dump({'assets_old': OLD, 'assets_new': NEW, 'files': sorted(files), 'swapped': len(swapped), **rep}, open(os.path.join(out, 'report.json'), 'w'), indent=1, ensure_ascii=False)
print(len(files), 'files in the upload folder;', len(rep['changed']), 'changed pages;', len(NEWP), 'new page;', len(rep['text']), 'text files')
for p, r in rep['changed'].items(): print('  changed', p, [x[0] + ':' + x[2][:70] for x in r])
for p, r in rep['new'].items(): print('  new', p, r)
for f, r in rep['text'].items(): print('  text', f, r)
