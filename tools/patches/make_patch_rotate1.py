#!/usr/bin/env python3
"""Live patch 2026-11-30-rotate1, on top of 2026-11-27-forms1 (which carries mail1, gsc1, ahrefs1, sectors1, seo4, seo3 and
bing1), so the host uploads one package. Mujib, 30 November 2026; both drafts approved the same day.

  1. Home, three captions. "Design beyond the brief" is joined by "Architecture is a collaborative act of discovery" and
     "Architecture collaborated and co-authored". One is drawn each time the site is opened, and again each time the visitor
     comes back to the top of Home (never the same twice in a row). The stored page keeps "Design beyond the brief", so nothing
     changes for search engines, for the first paint or for a reload inside a visit (the caption already on screen stays).
     Only site-7 (script), site-1 (two size rules) and the script loader get new names; no page's HTML changes.
  2. Design Snippet, four sets, one per quarter. design-snippet/index.html and its PDF are Set 1 (the live set with The Sheet
     in place of The Screen); design-snippet/sets/ holds Sets 2 to 4. The server shows the quarter's set at the page's and the
     PDF's own addresses, by the date, from a shuffled order drawn once for 2027 to 2036 (no set twice in a row). No script.
     The sets folder is closed to direct requests. No "Download PDF" in the header (it stays on the cover and as the PDF button).

Every page is rendered with the old and the new scripts; the patch asserts that no page's render changes.

Usage: make_patch_rotate1.py <forms1 out dir> <public folder> <design-snippet site dir (build_sets.py ... site)> <out dir>"""
import sys, os, re, json, shutil, hashlib, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sectors1'))
from render import render, normalize, sizes_of
prevout, pub, dsdir, out = sys.argv[1:5]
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
OLD = {k: asset(k + '.', '.js') for k in ['site-7', 'load']}; OLD['site-1'] = asset('site-1.', '.css'); NEW = {}
VERSION = '2026-11-30-rotate1'

# ============================== 1. Home: three captions ==============================
s7 = rd(os.path.join(full, OLD['site-7']))
assert 'caCaps' not in s7
s7 = sub(s7, '<h1>${Ea("Design beyond|the brief","dsp")}</h1>', '<h1${caPick()?` class="${caCaps[caCi][1]}"`:""}>${Ea(caCaps[caCi][0],"dsp")}</h1>', 1, 'home h1')
CAPS = ('const caCaps=[["Design beyond|the brief",""],["Architecture is|a collaborative act|of discovery","cp-l"],["Architecture|collaborated and|co-authored","cp-m"]];let caCi=-1;'
        # the stored page already shows the first caption: when it is on screen (no preloader over it) it stays, so the text never jumps
        'function caPick(){if(U||ne||caCi<0&&document.querySelector(".hero h1")&&!document.documentElement.classList.contains("pl-boot"))return caCi=0;'
        'let k=Math.random()*3|0;k===caCi&&(k=(k+1+(Math.random()*2|0))%3);return caCi=k}'
        # back at the top of Home: the next caption comes in with the site's own line rise, then settles and leaves as before
        'function caRe(e,go){const h=e.querySelector("h1");if(!h)return;caPick();h.className=caCaps[caCi][1];h.innerHTML=Ea(caCaps[caCi][0],"dsp");'
        'const E=h.querySelector(".rv"),H=[...h.querySelectorAll(".ln>span")];H.forEach(z=>{z.style.transition="none"});E.classList.add("pre");'
        'e.classList.remove("settled","clear");E.offsetWidth;H.forEach(z=>{z.style.transition=""});requestAnimationFrame(()=>E.classList.remove("pre"));go()}')
s7 = sub(s7, 'function Er(){const e=v(".hero");if(!e)return;', CAPS + 'function Er(){const e=v(".hero");if(!e)return;', 1, 'hero init')
s7 = sub(s7, 'Ut()||(h=g.isIntersecting&&g.intersectionRect.height>1,m&&(h?m.play().catch(()=>{}):m.pause()))',
         'Ut()||(h=g.isIntersecting&&g.intersectionRect.height>1,m&&(h?m.play().catch(()=>{}):m.pause()),g.isIntersecting?e._aw&&(e._aw=0,d=0,clearTimeout(i),caRe(e,n)):e._aw=1)', 1, 'hero observer')
NEW['site-7'] = f'assets/site-7.{h12(s7)}.js'; wr(os.path.join(full, NEW['site-7']), s7)
CSS = ('/* 30 November 2026: the two longer home captions take a smaller size, so their longest line fits like "Design beyond" */\n'
       '.hero h1.cp-l .dsp{font-size:clamp(34px,8.2vw,137px)}.hero h1.cp-m .dsp{font-size:clamp(39px,9.2vw,154px)}\n')
css = rd(os.path.join(full, OLD['site-1'])); assert '.cp-l' not in css
css = css + CSS if css.endswith('\n') else css + '\n' + CSS
NEW['site-1'] = f'assets/site-1.{h12(css)}.css'; wr(os.path.join(full, NEW['site-1']), css)
load = sub(rd(os.path.join(full, OLD['load'])), '"/' + OLD['site-7'] + '"', '"/' + NEW['site-7'] + '"', 1, 'load')
NEW['load'] = f'assets/load.{h12(load)}.js'; wr(os.path.join(full, NEW['load']), load)
for k in OLD: os.remove(os.path.join(full, OLD[k]))
PAGES = []
for d, _, fs in os.walk(full):
    for f in fs:
        if not f.endswith('.html'): continue
        p = os.path.join(d, f); t = rd(p)
        if '/' + OLD['load'] in t:
            t = sub(t, '/' + OLD['load'], '/' + NEW['load'], 1, p)
            if '/' + OLD['site-1'] in t: t = sub(t, '/' + OLD['site-1'], '/' + NEW['site-1'], 1, p)
            wr(p, t)
            if f == 'index.html': PAGES.append(re.sub(r'^//', '/', '/' + os.path.relpath(d, full).replace(os.sep, '/').strip('.') + '/'))
PAGES.sort(); print(len(PAGES), 'pages to compare')
old, e1 = render(base, PAGES, [pub], feeds=True)
new, e2 = render(full, PAGES, [pub], feeds=True)
assert not e1 and not e2, (e1[:3], e2[:3])
So, Sn = sizes_of(base), sizes_of(full)
def as_new(t):
    for k in OLD: t = t.replace('/' + OLD[k], '/' + NEW[k])
    return t
changed = [p for p in PAGES if as_new(normalize(old[p], So)) != normalize(new[p], Sn)]
if changed:   # a page can differ by timing alone: render those once more, both ways
    old2, _ = render(base, changed, [pub]); new2, _ = render(full, changed, [pub])
    changed = [p for p in changed if as_new(normalize(old2[p], So)) != normalize(new2[p], Sn)]
assert not changed, ('pages whose render changed', changed)
FO, FN = old['__feeds__'], new['__feeds__']
assert all(FO[k] == FN[k] for k in ['md', 'files']), 'search files changed'

# ============================== 2. Design Snippet: four sets, one per quarter ==============================
PDF1 = 'Collaborative-Architecture-Design-Snippet.pdf'
ds = os.path.join(full, 'design-snippet')
live_ds = rd(os.path.join(ds, 'index.html'))
shutil.rmtree(ds); shutil.copytree(os.path.join(dsdir, 'design-snippet'), ds)
SETFILES = ['index.html', PDF1] + [f'sets/set-{n:02d}.html' for n in (2, 3, 4)] + [f'sets/Collaborative-Architecture-Design-Snippet-Set-{n:02d}.pdf' for n in (2, 3, 4)]
assert sorted(os.path.relpath(os.path.join(d, f), ds).replace(os.sep, '/') for d, _, fs in os.walk(ds) for f in fs) == sorted(SETFILES)
head_of = lambda t: re.sub(r'<style>.*?</style>', '', t[:t.index('</head>')], flags=re.S)
for n, f in enumerate(['index.html'] + SETFILES[2:5], 1):
    t = rd(os.path.join(ds, f))
    assert head_of(t) == head_of(live_ds), ('the head of the page changed', f)          # title, description, canonical and share picture as live
    assert t.count('Download PDF') == 1 and t.count(f'href="/design-snippet/{PDF1}"') == 2 and f'Set {n:02d}</span>' in t and '/sets/' not in t, f
    assert '<script' not in t and 'href="https://collaborativearchitecture.com/design-snippet/"' in t, f

# the order: one draw now for 2027 to 2036; Set 1 stays until the end of 2026 and returns whenever no rule applies
rnd = random.Random(20261130); order, last = {}, 1
for y in range(2027, 2037):
    for q in (1, 2, 3, 4):
        last = rnd.choice([s for s in (1, 2, 3, 4) if s != last]); order[(y, q)] = last
QM = {1: '0[1-3]', 2: '0[4-6]', 3: '0[7-9]', 4: '1[0-2]'}
def quarters_of(s, sep):   # a pattern over year and month, e.g. 2027(0[1-3]|1[0-2])|2028(0[4-6])
    ys = {}
    for (y, q), v in order.items():
        if v == s: ys.setdefault(y, []).append(QM[q])
    return '|'.join(f'{y}{sep}({"|".join(m)})' for y, m in sorted(ys.items()))
import datetime
def set_on(day):
    ym = day.strftime('%Y%m'); hit = [s for s in (2, 3, 4) if re.match('^(' + quarters_of(s, '') + ')$', ym)]
    assert len(hit) <= 1; return hit[0] if hit else 1
d0 = datetime.date(2026, 1, 1)
for i in range(366 * 13):
    day = d0 + datetime.timedelta(days=i)
    assert set_on(day) == order.get((day.year, (day.month - 1) // 3 + 1), 1), day
seq = [order[k] for k in sorted(order)]
assert all(a != b for a, b in zip([1] + seq, seq)) and all(seq.count(s) >= 6 for s in (1, 2, 3, 4)), seq
print('order 2027-2036:', ' '.join(f"{y}:{''.join(str(order[(y, q)]) for q in (1, 2, 3, 4))}" for y in range(2027, 2037)))

# other files that name the exercises or the page's date
llm = rd(os.path.join(full, 'llms.txt'))
llm = sub(llm, 'in three levels: Interns (The Rods, The Screen), Junior Architects (The Kit, The Field) and Advanced (The Canopy, The Facade); also as a PDF,',
          'in three levels (Interns, Junior Architects and Advanced), with a new set of exercises every quarter; also as a PDF,', 1, 'llms.txt')
wr(os.path.join(full, 'llms.txt'), llm)
sm = rd(os.path.join(full, 'sitemap.xml'))
sm = sub(sm, '<loc>https://collaborativearchitecture.com/design-snippet/</loc><lastmod>2026-11-26</lastmod>', '<loc>https://collaborativearchitecture.com/design-snippet/</loc><lastmod>2026-11-30</lastmod>', 1, 'sitemap')
wr(os.path.join(full, 'sitemap.xml'), sm)
wr(os.path.join(full, 'version.txt'), f'Collaborative Architecture website\nversion {VERSION}\n'
   'patch on top of 2026-11-23-snippet1 (includes 2026-11-27-forms1, 2026-11-27-mail1, 2026-11-26-gsc1, 2026-11-26-ahrefs1, 2026-11-26-sectors1, '
   '2026-11-25-seo4, 2026-11-24-seo3 and 2026-11-24-bing1)\n')

# ============================== 3. server rules ==============================
NOTE = '30 November 2026 (Mujib, patch rotate1): the Design Snippet changes every quarter.'
ht = rd(os.path.join(prev, 'upload', '.htaccess')); assert 'design-snippet' not in ht
A = ['# ' + NOTE + ' design-snippet/index.html and its PDF are Set 1; Sets 2 to 4 are in',
     '# design-snippet/sets/ and are shown at the same two addresses in their quarters (the server\'s date; order drawn once for 2027 to 2036,',
     '# tools/patches/make_patch_rotate1.py). The sets folder itself is closed: only the two addresses reach it.',
     r'RewriteCond %{THE_REQUEST} !^\S+\s+/design-snippet/(index\.html|Collaborative-Architecture-Design-Snippet\.pdf)?(\?\S*)?\s',
     r'RewriteRule ^design-snippet/sets(/|$) - [G,L]']
for s in (2, 3, 4):
    c = 'RewriteCond %{TIME_YEAR}%{TIME_MON} ^(' + quarters_of(s, '') + ')$'
    A += [c, rf'RewriteRule ^design-snippet/(index\.html)?$ design-snippet/sets/set-{s:02d}.html [L]',
          c, rf'RewriteRule ^design-snippet/Collaborative-Architecture-Design-Snippet\.pdf$ design-snippet/sets/Collaborative-Architecture-Design-Snippet-Set-{s:02d}.pdf [L]']
ht = sub(ht, '# AI assistants that ask for Markdown (Accept: text/markdown)', '\n'.join(A) + '\n\n# AI assistants that ask for Markdown (Accept: text/markdown)', 1, 'htaccess rewrite')
ht = sub(ht, '  <FilesMatch "^(index|404)\\.html$">',
         '  # ' + NOTE + ' Its PDF is checked with the server each time, so a browser never keeps last quarter\'s\n'
         '  <FilesMatch "^Collaborative-Architecture-Design-Snippet(-Set-0[234])?\\.pdf$">\n    Header set Cache-Control "public, max-age=0, must-revalidate"\n  </FilesMatch>\n'
         '  <FilesMatch "^(index|404)\\.html$">', 1, 'htaccess headers')

ng = rd(os.path.join(prev, 'nginx.conf')); assert 'design-snippet' not in ng
m = re.search(r'\n  location / \{\n(.*?)\n  \}\n\}\n$', ng, flags=re.S); assert m, 'nginx location /'
body = [l for l in m.group(1).split('\n') if 'try_files' not in l and '$ca_md' not in l]
assert len(body) == 5 and body[0].strip() == 'if ($ca_refuse) { return 403; }' and all('add_header' in l for l in body[1:]), body
B = '\n'.join(body)
ngmap = ('# ' + NOTE + ' The quarter\'s set, by the server\'s date; empty means Set 1, the files at the\n'
         '# addresses themselves (order drawn once for 2027 to 2036, tools/patches/make_patch_rotate1.py)\n'
         'map $time_iso8601 $ca_ds { default ""; ' + ' '.join(f'"~^({quarters_of(s, "-")})-" "{s:02d}";' for s in (2, 3, 4)) + ' }\n')
ng = sub(ng, 'map $http_accept $ca_md {', ngmap + 'map $http_accept $ca_md {', 1, 'nginx map')
ngloc = ('  # ' + NOTE + ' Sets 2 to 4 are in /design-snippet/sets/, closed to direct requests, and are\n'
         '  # shown at the page\'s and the PDF\'s own addresses in their quarters\n'
         '  location ^~ /design-snippet/sets/ {\n    internal;\n    types { text/html html; application/pdf pdf; }\n' + B + '\n    try_files $uri =404;\n  }\n'
         '  location ~ ^/design-snippet(/(index\\.html)?)?$ {\n    if ($ca_ds) { rewrite ^ /design-snippet/sets/set-$ca_ds.html last; }\n' + B + '\n    try_files /design-snippet/index.html =404;\n  }\n'
         '  location = /design-snippet/Collaborative-Architecture-Design-Snippet.pdf {\n'
         '    if ($ca_ds) { rewrite ^ /design-snippet/sets/Collaborative-Architecture-Design-Snippet-Set-$ca_ds.pdf last; }\n    types { application/pdf pdf; }\n' + B + '\n    try_files $uri =404;\n  }\n')
ng = sub(ng, '\n  location / {\n', '\n' + ngloc + '  location / {\n', 1, 'nginx locations')

hd = rd(os.path.join(prev, 'upload', '_headers')); rdr = rd(os.path.join(prev, 'upload', '_redirects')); assert 'design-snippet' not in hd + rdr
hd = hd.rstrip('\n') + '\n# ' + NOTE + ' Its PDF is checked with the server each time\n/design-snippet/Collaborative-Architecture-Design-Snippet.pdf\n  Cache-Control: public, max-age=0, must-revalidate\n'
rdr = rdr.rstrip('\n') + '\n# ' + NOTE + ' On these hosts, which cannot choose a file by the date, Set 1 stays; the other sets are closed\n/design-snippet/sets/* /404.html 404\n'

# ============================== 4. the upload folder ==============================
pd = os.path.join(out, 'patch'); up = os.path.join(pd, 'upload'); shutil.copytree(os.path.join(prev, 'upload'), up)
for k in OLD:
    if os.path.exists(os.path.join(up, OLD[k])): os.remove(os.path.join(up, OLD[k]))
shutil.rmtree(os.path.join(up, 'design-snippet'), ignore_errors=True)
news = [NEW[k] for k in NEW] + ['design-snippet/' + f for f in SETFILES]
for d, _, fs in os.walk(full):
    for f in fs:
        rel = os.path.relpath(os.path.join(d, f), full).replace(os.sep, '/')
        if os.path.exists(os.path.join(up, rel)) or rel in news:
            os.makedirs(os.path.dirname(os.path.join(up, rel)), exist_ok=True); shutil.copyfile(os.path.join(full, rel), os.path.join(up, rel))
wr(os.path.join(up, '.htaccess'), ht); wr(os.path.join(up, '_headers'), hd); wr(os.path.join(up, '_redirects'), rdr); wr(os.path.join(pd, 'nginx.conf'), ng)
for f in ['llms.txt', 'sitemap.xml', 'version.txt', 'index.html'] + news: assert os.path.isfile(os.path.join(up, f)), f
for d, _, fs in os.walk(up):   # nothing in the upload folder that the full site would not serve, apart from the server and api files
    for f in fs:
        rel = os.path.relpath(os.path.join(d, f), up).replace(os.sep, '/')
        if rel.startswith('api/') or rel in ('.htaccess', '_headers', '_redirects'): continue
        assert os.path.isfile(os.path.join(full, rel)), ('stale file in upload', rel)
        assert open(os.path.join(full, rel), 'rb').read() == open(os.path.join(up, rel), 'rb').read(), ('upload differs from the full site', rel)
dele = [l.strip() for l in open(os.path.join(prev, 'DELETE.txt')) if l.strip()] + [OLD['site-1'], OLD['site-7'], OLD['load']]
assert not any(os.path.exists(os.path.join(full, x)) for x in dele)
open(os.path.join(pd, 'DELETE.txt'), 'w', newline='\r\n').write('\n'.join(dele) + '\n')
shutil.copyfile(os.path.join(prev, 'indexnow-urls.txt'), os.path.join(pd, 'indexnow-urls.txt'))
urls = open(os.path.join(pd, 'indexnow-urls.txt')).read().split()
assert 'https://collaborativearchitecture.com/design-snippet/' in urls and 'https://collaborativearchitecture.com/' in urls
n = sum(len(fs) for _, _, fs in os.walk(up))
json.dump({'old': OLD, 'new': NEW, 'pages_compared': len(PAGES), 'order': {f'{y}Q{q}': s for (y, q), s in sorted(order.items())}}, open(os.path.join(out, 'rotate1.json'), 'w'), indent=1)
print(n, 'files in the upload folder; assets', OLD, '->', NEW)
shutil.copyfile(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rotate1', 'README-HOST.txt'), os.path.join(pd, 'README-HOST.txt'))
