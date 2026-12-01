#!/usr/bin/env python3
"""Live patch 2026-12-01-press1, on top of 2026-11-30-explore1 (live on 1 December 2026; it carries rotate1, forms1, mail1, gsc1,
ahrefs1, sectors1, seo4, seo3 and bing1), so the host uploads one package. Mujib, 1 December 2026.

  Media Hub (/news/press/): "Request the press kit" opens an email to publications@collaborativearchitecture.com, no longer to
  enquiry@. Nothing else changes: site-7 and the script loader get new names, the stored HTML of News and of the Media Hub (the
  same block at two addresses) carries the new address, and the patch asserts that they are the only pages whose render changes and that the address is the only change. The stylesheet,
  the server files and every animation are those of explore1.

Usage: make_patch_press1.py <explore1 out dir> <public folder> <out dir>"""
import sys, os, re, json, shutil, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'sectors1'))
from render import render, normalize, sizes_of
prevout, pub, out = sys.argv[1:4]
base, prev = os.path.join(prevout, 'full'), os.path.join(prevout, 'patch')
full = os.path.join(out, 'full'); shutil.rmtree(out, ignore_errors=True); shutil.copytree(base, full)
rd = lambda p: open(p, encoding='utf-8', newline='').read()
def wr(p, t): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8', newline='').write(t)
h12 = lambda t: hashlib.sha256(t.encode('utf-8')).hexdigest()[:12]
def sub(t, a, b, n=1, what=''):
    c = t.count(a)
    if c != n: raise SystemExit(f'{what}: expected {n} of {a[:100]!r}, found {c}')
    return t.replace(a, b)
def asset(prefix, ext):
    f = [x for x in os.listdir(os.path.join(full, 'assets')) if x.startswith(prefix) and x.endswith(ext)]
    assert len(f) == 1, (prefix, f); return 'assets/' + f[0]
OLD = {k: asset(k + '.', '.js') for k in ['site-7', 'load']}; NEW = {}
VERSION = '2026-12-01-press1'; SITE = 'https://collaborativearchitecture.com'; PUBS = 'publications@collaborativearchitecture.com'

s7 = rd(os.path.join(full, OLD['site-7'])); assert PUBS not in s7
s7 = sub(s7, '<a class="btn" href="mailto:${p(O.CFG.email)}?subject=${encodeURIComponent("Press kit request")}">Request the press kit</a>',
         '<a class="btn" href="mailto:' + PUBS + '?subject=${encodeURIComponent("Press kit request")}">Request the press kit</a>', 1, 'press kit')
NEW['site-7'] = f'assets/site-7.{h12(s7)}.js'; wr(os.path.join(full, NEW['site-7']), s7)
load = sub(rd(os.path.join(full, OLD['load'])), '"/' + OLD['site-7'] + '"', '"/' + NEW['site-7'] + '"', 1, 'load')
NEW['load'] = f'assets/load.{h12(load)}.js'; wr(os.path.join(full, NEW['load']), load)
for k in OLD: os.remove(os.path.join(full, OLD[k]))
PAGES = []
for d, _, fs in os.walk(full):
    for f in fs:
        if not f.endswith('.html'): continue
        p = os.path.join(d, f); t = rd(p)
        if '/' + OLD['load'] in t:
            wr(p, sub(t, '/' + OLD['load'], '/' + NEW['load'], 1, p))
            if f == 'index.html': PAGES.append(re.sub(r'^//', '/', '/' + os.path.relpath(d, full).replace(os.sep, '/').strip('.') + '/'))
PAGES.sort(); print(len(PAGES), 'pages to compare')
MH = ['/news/', '/news/press/']   # the Media Hub is a part of News and has its own address
A = 'href="mailto:enquiry@collaborativearchitecture.com?subject=Press%20kit%20request">Request the press kit</a>'
B = 'href="mailto:' + PUBS + '?subject=Press%20kit%20request">Request the press kit</a>'
for m in MH:
    pf = os.path.join(full, m.strip('/'), 'index.html'); wr(pf, sub(rd(pf), A, B, 1, 'Media Hub page ' + m))

old, e1 = render(base, PAGES, [pub], feeds=True)
new, e2 = render(full, PAGES, [pub], feeds=True)
assert not e1 and not e2, (e1[:3], e2[:3])
So, Sn = sizes_of(base), sizes_of(full)
def as_new(t):
    for k in OLD: t = t.replace('/' + OLD[k], '/' + NEW[k])
    return t
diff = lambda O, N: [p for p in PAGES if as_new(normalize(O[p], So)) != normalize(N[p], Sn)]
changed = diff(old, new)
if set(changed) - set(MH):   # a page can differ by timing alone: render those once more, both ways
    again = sorted(set(changed) - set(MH)); o2, _ = render(base, again, [pub]); n2, _ = render(full, again, [pub])
    old.update(o2); new.update(n2); changed = diff(old, new)
assert changed == MH, ('pages whose render changed', changed)
for m in MH: assert as_new(normalize(old[m], So)).replace(A, B) == normalize(new[m], Sn), ('more than the address changed', m)
FO, FN = old['__feeds__'], new['__feeds__']
assert all(FO[k] == FN[k] for k in ['md', 'files']), 'search files changed'
sm = rd(os.path.join(full, 'sitemap.xml'))
sm2 = sm
for m in MH: sm2 = re.sub(r'(<url><loc>' + re.escape(SITE + m) + r'</loc><lastmod>)[0-9-]+(</lastmod>)', r'\g<1>2026-12-01\2', sm2)
assert sm2 != sm
wr(os.path.join(full, 'sitemap.xml'), sm2)
wr(os.path.join(full, 'version.txt'), f'Collaborative Architecture website\nversion {VERSION}\n'
   'patch on top of 2026-11-23-snippet1 (includes 2026-11-30-explore1, 2026-11-30-rotate1, 2026-11-27-forms1, 2026-11-27-mail1, 2026-11-26-gsc1, '
   '2026-11-26-ahrefs1, 2026-11-26-sectors1, 2026-11-25-seo4, 2026-11-24-seo3 and 2026-11-24-bing1)\n')

pd = os.path.join(out, 'patch'); up = os.path.join(pd, 'upload'); shutil.copytree(os.path.join(prev, 'upload'), up)
for k in OLD:
    if os.path.exists(os.path.join(up, OLD[k])): os.remove(os.path.join(up, OLD[k]))
news = [NEW[k] for k in NEW]
for d, _, fs in os.walk(full):
    for f in fs:
        rel = os.path.relpath(os.path.join(d, f), full).replace(os.sep, '/')
        if os.path.exists(os.path.join(up, rel)) or rel in news:
            os.makedirs(os.path.dirname(os.path.join(up, rel)), exist_ok=True); shutil.copyfile(os.path.join(full, rel), os.path.join(up, rel))
for f in ['.htaccess', '_headers', '_redirects']: assert rd(os.path.join(up, f)) == rd(os.path.join(prev, 'upload', f)), f
shutil.copyfile(os.path.join(prev, 'nginx.conf'), os.path.join(pd, 'nginx.conf'))
for d, _, fs in os.walk(up):
    for f in fs:
        rel = os.path.relpath(os.path.join(d, f), up).replace(os.sep, '/')
        if rel.startswith('api/') or rel in ('.htaccess', '_headers', '_redirects'): continue
        assert open(os.path.join(full, rel), 'rb').read() == open(os.path.join(up, rel), 'rb').read(), ('upload differs from the full site', rel)
dele = [l.strip() for l in open(os.path.join(prev, 'DELETE.txt')) if l.strip()] + [OLD['site-7'], OLD['load']]
assert not any(os.path.exists(os.path.join(full, x)) for x in dele)
open(os.path.join(pd, 'DELETE.txt'), 'w', newline='\r\n').write('\n'.join(dele) + '\n')
shutil.copyfile(os.path.join(prev, 'indexnow-urls.txt'), os.path.join(pd, 'indexnow-urls.txt'))
shutil.copyfile(os.path.join(HERE, 'press1', 'README-HOST.txt'), os.path.join(pd, 'README-HOST.txt'))
n = sum(len(fs) for _, _, fs in os.walk(up))
json.dump({'old': OLD, 'new': NEW, 'pages_compared': len(PAGES)}, open(os.path.join(out, 'press1.json'), 'w'), indent=1)
print(n, 'files in the upload folder; assets', OLD, '->', NEW)
