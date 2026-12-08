#!/usr/bin/env python3
"""Put "Resources" into the live site's own files: the menu of every page, Home's "Go to" list, the sitemap and the files for AI assistants.
Works on the last full package sent to the host (the files that are live) and writes only the files that change.
Usage: site_patch.py <baseline upload dir> <out dir> <version name> [folder of right-sized pictures]"""
import sys, os, re, hashlib, glob, json
base, out, VER = sys.argv[1:4]; VAR = sys.argv[4] if len(sys.argv) > 4 else ''; up = os.path.join(out, 'upload'); O = 'https://collaborativearchitecture.com'; DAY = '2026-12-06'; DAYW = '6 December 2026'
rd = lambda p: open(p, encoding='utf-8', newline='').read()
def wr(rel, t): p = os.path.join(up, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8', newline='').write(t)
def one(s, a, b, what): assert s.count(a) == 1, (what, s.count(a)); return s.replace(a, b)
h12 = lambda t: hashlib.sha256(t.encode('utf-8')).hexdigest()[:12]

# 1. Home's "Go to" list in the site script (the page is drawn from it), under a new file name, and the loader that names it
s7 = glob.glob(os.path.join(base, 'assets', 'site-7.*.js')); ld = glob.glob(os.path.join(base, 'assets', 'load.*.js')); assert len(s7) == 1 and len(ld) == 1
old7, oldl = os.path.basename(s7[0]), os.path.basename(ld[0])
js = one(rd(s7[0]), '<a href="#news">Studio <i>Now</i></a><a href="#contact">Contact</a></nav>', '<a href="#news">Studio <i>Now</i></a><a href="/resources/" target="_self">Resources</a><a href="#contact">Contact</a></nav>', 'go to in script')
new7 = 'site-7.' + h12(js) + '.js'; wr('assets/' + new7, js)
lj = one(rd(ld[0]), '/assets/' + old7, '/assets/' + new7, 'loader')
# 1b. right-sized copies of the widest pictures: each is listed in the site's size list, which the site's own picker reads
gone = [old7, oldl]
if VAR:
    import shutil
    from PIL import Image
    sz = glob.glob(os.path.join(base, 'assets', 'sizes.*.js')); assert len(sz) == 1; olds = os.path.basename(sz[0]); t = rd(sz[0]); a0 = t.index('{'); a1 = t.rindex('}') + 1
    D = json.loads(t[a0:a1]); assert t[:a0] + json.dumps(D, separators=(',', ':'), ensure_ascii=False) + t[a1:] == t, 'size list does not round-trip'
    added = 0
    for p in sorted(glob.glob(os.path.join(VAR, 'img', '**', '*-w*.webp'), recursive=True)):
        rel = os.path.relpath(p, VAR).replace(os.sep, '/'); m = re.match(r'(img/.+)-w(\d+)\.webp$', rel); key = m.group(1) + '.webp'; w = int(m.group(2))
        W, H = D[key][0], D[key][1]; iw, ih = Image.open(p).size; assert iw == w and abs(ih - H * w / W) <= 1 and w < W, (rel, iw, ih, W, H)
        assert not os.path.exists(os.path.join(base, rel)), rel
        if w not in D[key][2]: D[key][2] = sorted(D[key][2] + [w]); added += 1
        os.makedirs(os.path.dirname(os.path.join(up, rel)), exist_ok=True); shutil.copyfile(p, os.path.join(up, rel))
    ts = t[:a0] + json.dumps(D, separators=(',', ':'), ensure_ascii=False) + t[a1:]; news = 'sizes.' + h12(ts) + '.js'; wr('assets/' + news, ts)
    lj = one(lj, '/assets/' + olds, '/assets/' + news, 'loader sizes'); gone.append(olds); print(added, 'right-sized pictures listed |', olds, '->', news)
newl = 'load.' + h12(lj) + '.js'; wr('assets/' + newl, lj)

# 2. every page: the menu entry (after News, before Contact) and the loader's new name; Home also its "Go to" list as written in the page
MENU = re.compile(r'(<a href="/news/" data-nav="news"(?: aria-current="page")?>News</a>\n      )(<a href="/contact/" data-nav="contact")'); ADD = '<a href="/resources/" target="_self" data-nav="resources">Resources</a>\n      '
pages = []; skipped = []
for p in sorted(glob.glob(os.path.join(base, '**', '*.html'), recursive=True)):
    rel = os.path.relpath(p, base).replace(os.sep, '/'); t = rd(p)
    if 'class="menu-links' not in t: skipped.append(rel); assert oldl not in t, rel; continue
    assert len(MENU.findall(t)) == 1, rel
    n = one(MENU.sub(lambda m: m.group(1) + ADD + m.group(2), t), '/assets/' + oldl, '/assets/' + newl, rel + ' loader')
    if rel == 'index.html': n = one(n, '<a href="/news/">Studio <i>Now</i></a><a href="/contact/">Contact</a></nav>', '<a href="/news/">Studio <i>Now</i></a><a href="/resources/" target="_self">Resources</a><a href="/contact/">Contact</a></nav>', 'go to on Home')
    # the footer (8 December 2026): "Ethical framework" below "Privacy policy", above "Cookie settings"
    PRIV = '<li><a href="/privacy/">Privacy policy</a></li>'; EFL = '<li><a href="/resources/ethical-framework/" target="_self">Ethical framework</a></li>'
    if '<footer' in n: n = one(n, PRIV, PRIV + EFL, rel + ' footer')
    grow = len(ADD) + (len('<a href="/resources/" target="_self">Resources</a>') if rel == 'index.html' else 0) + (len(EFL) if '<footer' in t else 0)
    assert len(n) - len(t) == grow and old7 not in n, (rel, len(n) - len(t)); wr(rel, n); pages.append(rel)

# 3. sitemap, llms.txt, llms-full.txt
sm = rd(os.path.join(base, 'sitemap.xml')); anchor = f'<url><loc>{O}/contact/</loc>'
sm = one(sm, anchor, f'<url><loc>{O}/resources/</loc><lastmod>{DAY}</lastmod><priority>0.6</priority></url>\n'
    f'<url><loc>{O}/resources/collaborative-methods/</loc><lastmod>{DAY}</lastmod><priority>0.7</priority><image:image><image:loc>{O}/img/share/collaborative-methods.jpg</image:loc></image:image></url>\n'
    f'<url><loc>{O}/resources/ethical-framework/</loc><lastmod>{DAY}</lastmod><priority>0.5</priority></url>\n' + anchor, 'sitemap')
assert sm.count('<url>') == rd(os.path.join(base, 'sitemap.xml')).count('<url>') + 3; wr('sitemap.xml', sm)
ll = rd(os.path.join(base, 'llms.txt')); a = '- [Design Snippet](' + O + '/design-snippet/)'
ll = one(ll, a, f'- [Resources]({O}/resources/): how the studio builds partnerships with clients, consultants and collaborators; the public part is Collaborative Methods, and the client, consultant and studio documents are open by authorization only\n'
    f'- [Collaborative Methods]({O}/resources/collaborative-methods/): how the studio delivers its projects: the four principles (Innovative, Responsive, Performative, Collaborative), the mapping tools, and the two pathways for private commissions and for corporate and public projects; plain text at {O}/resources/collaborative-methods/index.md\n'
    f'- [Ethical Framework]({O}/resources/ethical-framework/): the studio policy that guides how Collaborative Architecture accepts projects, works with clients, consultants and collaborators, and delivers its work; plain text at {O}/resources/ethical-framework/index.md\n' + a, 'llms')
ll = re.sub(r'^Last updated: .*$', 'Last updated: ' + DAYW, ll, count=1, flags=re.M); wr('llms.txt', ll)
lf = rd(os.path.join(base, 'llms-full.txt')); lf = re.sub(r'^Last updated: .*$', 'Last updated: ' + DAYW, lf, count=1, flags=re.M)
add = ''
for u in ('resources/', 'resources/collaborative-methods/', 'resources/ethical-framework/'):
    md = rd(os.path.join(up, u, 'index.md')).strip(); add += f'\n---\n\n<!-- {O}/{u} -->\n\n{md}\n'
a = f'\n---\n\n<!-- {O}/contact/ -->'; lf = one(lf, a, add + a, 'llms-full'); wr('llms-full.txt', lf)

# 4. version, and the two files that are no longer used
v = rd(os.path.join(base, 'version.txt')).split('\n'); was = v[1].replace('version ', '')
wr('version.txt', f'Collaborative Architecture website\nversion {VER}\npatch on top of {was} (the Resources section: public pages, private sign-in and documents; "Resources" in the menu and on Home; sitemap and llms files. The files in api/ other than resources.php are not part of it.)\n')
json.dump({'pages': pages, 'skipped': skipped, 'old': gone, 'new': [new7, newl], 'base_version': was}, open(os.path.join(out, 'site-patch.json'), 'w'), indent=1)
print(len(pages), 'pages; not touched:', skipped, '|', old7, '->', new7, '|', oldl, '->', newl, '| on top of', was)
