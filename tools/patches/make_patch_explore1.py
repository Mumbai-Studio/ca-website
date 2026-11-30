#!/usr/bin/env python3
"""Live patch 2026-11-30-explore1, on top of 2026-11-30-rotate1 (which carries forms1, mail1, gsc1, ahrefs1, sectors1, seo4, seo3
and bing1), so the host uploads one package. Mujib, 30 November 2026, from his sketch; draft 6 approved the same day.

  Home: a white page after the red Awards page (Recognized internationally), before the next featured project. A red box,
  "Explore More Featured" (More Featured in red italics, blinking as Now does in Studio Now), scrolls to the next featured
  project. Under it "or", "Go to" and, in the menu's red type, Studio, Work, Expertise, Awards, Research (the Collaborative Lab),
  Collaborative Logs (the LinkedIn newsletter, in a new tab), Newsletters (the sign-up page, /lab/newsletters/), Studio Now (Now
  in italics; the News page) and Contact.

  site-7 (template and the box's click), site-1 (styles) and the script loader get new names. Home's stored HTML gains the
  section: the difference between a render with the old and the new scripts is carried onto the live page, and the patch asserts
  that Home is the only page whose render changes and that the section is the only change. The server files are rotate1's.

Usage: make_patch_explore1.py <rotate1 out dir> <public folder> <out dir>"""
import sys, os, re, json, shutil, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'sectors1'))
from render import render, normalize, sizes_of, carry, carry_lines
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
OLD = {k: asset(k + '.', '.js') for k in ['site-7', 'load']}; OLD['site-1'] = asset('site-1.', '.css'); NEW = {}
VERSION = '2026-11-30-explore1'; SITE = 'https://collaborativearchitecture.com'

# ============================== 1. scripts and styles ==============================
XM = ('<section class="xm" data-tone="light" aria-label="Explore more featured projects">\n'
      '    <div class="xm-in">\n'
      '      <button type="button" class="xm-b" data-xm>Explore <i class="xm-i">More Featured</i></button>\n'
      '      <p class="xm-t"><span>or</span>Go to</p>\n'
      '      <nav class="xm-l dsp" aria-label="Sections of the site"><a href="#studio">Studio</a><a href="#work">Work</a><a href="#expertise">Expertise</a><a href="#awards">Awards</a>'
      '<a href="#lab">Research</a><a href="https://www.linkedin.com/newsletters/collaborative-logs-7413949544054530048/" target="_blank" rel="noopener">Collaborative Logs</a>'
      '<a href="#lab-newsletters">Newsletters</a><a href="#news">Studio <i>Now</i></a><a href="#contact">Contact</a></nav>\n'
      '    </div>\n  </section>\n  ')
s7 = rd(os.path.join(full, OLD['site-7'])); assert 'data-xm' not in s7
ANCH = ('      <p style="margin-top:24px"><a class="lk" href="#awards">All awards →</a></p>\n    </div>\n  </section>\n  ')
NEXT = '${C.panels.slice(s).map((o,n)=>ys(o,s+n)).join("")}'
s7 = sub(s7, ANCH + NEXT, ANCH + XM + NEXT, 1, 'home template')
s7 = sub(s7, 'function Er(){const e=v(".hero");if(!e)return;',
         'document.addEventListener("click",e=>{const b=e.target.closest&&e.target.closest("[data-xm]");if(!b)return;const n=b.closest("section").nextElementSibling;'
         'n&&n.scrollIntoView({behavior:lt||tt?"auto":"smooth",block:"start"})});function Er(){const e=v(".hero");if(!e)return;', 1, 'box click')
NEW['site-7'] = f'assets/site-7.{h12(s7)}.js'; wr(os.path.join(full, NEW['site-7']), s7)
CSS = ('/* 30 November 2026 (Mujib): Explore More Featured, the white page after Recognized internationally on Home */\n'
       '.xm{background:#fff;color:var(--ink);min-height:100vh;min-height:100svh;box-sizing:border-box;padding:calc(var(--hdr) + 16px) var(--gut) clamp(14px,3vh,56px);display:grid;place-items:center;text-align:center}\n'
       '.xm-in{display:grid;justify-items:center;gap:clamp(12px,2.3vh,30px)}\n'
       '.xm-b{appearance:none;background:none;cursor:pointer;border:2px solid var(--crimson);border-radius:0;color:var(--ink);font:700 clamp(21px,min(2.3vw,3.9vh),36px)/1 var(--body);padding:.62em 1.5em .68em;letter-spacing:.01em}\n'
       '.xm-b:hover,.xm-b:focus-visible{background:var(--crimson);color:#fff}.xm-b:hover .xm-i,.xm-b:focus-visible .xm-i{color:#fff}.xm-b:focus-visible{outline:2px solid var(--ink);outline-offset:4px}\n'
       '.xm-i{font-style:italic;color:var(--crimson);animation:cnowblink 1.6s ease-in-out infinite}.cap .xm-i,html.mheld .xm-i{animation:none!important}\n'
       '.xm-t{margin:0;font:700 clamp(18px,min(1.7vw,3.1vh),27px)/1.25 var(--body)}.xm-t span{display:block;margin-bottom:.25em;font-weight:400}\n'
       '.xm-l{display:grid;justify-items:center}\n'
       '.xm-l a{color:var(--crimson);text-decoration:none;font-size:clamp(28px,min(9.4vw,5.7vh),72px);line-height:.92;padding:0 0 3px}.xm-l a i{font-style:italic}\n'
       '.xm-l a:hover,.xm-l a:focus-visible{color:var(--crimson-deep);text-decoration:underline;text-decoration-thickness:3px;text-underline-offset:6px}\n')
css = rd(os.path.join(full, OLD['site-1'])); assert '.xm-b' not in css and '@keyframes cnowblink' in css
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

# ============================== 2. renders: Home gains the section, nothing else changes ==============================
old, e1 = render(base, PAGES, [pub], feeds=True)
new, e2 = render(full, PAGES, [pub], feeds=True)
assert not e1 and not e2, (e1[:3], e2[:3])
So, Sn = sizes_of(base), sizes_of(full)
def as_new(t):
    for k in OLD: t = t.replace('/' + OLD[k], '/' + NEW[k])
    return t
diff = lambda O, N: [p for p in PAGES if as_new(normalize(O[p], So)) != normalize(N[p], Sn)]
changed = diff(old, new)
if set(changed) - {'/'}:   # a page can differ by timing alone: render those once more, both ways
    again = sorted(set(changed) - {'/'}); o2, _ = render(base, again, [pub]); n2, _ = render(full, again, [pub])
    old.update(o2); new.update(n2); changed = diff(old, new)
assert changed == ['/'], ('pages whose render changed', changed)
pf = os.path.join(full, 'index.html'); live = rd(pf)
t, rep = carry(live, as_new(normalize(old['/'], So)), normalize(new['/'], Sn))
m = re.search(r'<section class="xm".*?</section>', t, re.S); assert m and t.count('class="xm"') == 1
sec = m.group(0)
assert t.replace(sec, '') .replace('  \n', '\n') == live.replace('  \n', '\n') or len(t) - len(live) - len(sec) in range(0, 12), 'more than the section changed on Home'
assert re.sub(r'\s+', '', t.replace(sec, '')) == re.sub(r'\s+', '', live), 'more than the section changed on Home'
LINKS = re.findall(r'<a href="([^"]+)"[^>]*>(.*?)</a>', sec)
assert LINKS == [('/studio/', 'Studio'), ('/work/', 'Work'), ('/expertise/', 'Expertise'), ('/awards/', 'Awards'), ('/lab/', 'Research'),
                 ('https://www.linkedin.com/newsletters/collaborative-logs-7413949544054530048/', 'Collaborative Logs'), ('/lab/newsletters/', 'Newsletters'),
                 ('/news/', 'Studio <i>Now</i>'), ('/contact/', 'Contact')], LINKS
for a, _ in LINKS: assert a.startswith('https://www.linkedin.com/') or os.path.isfile(os.path.join(full, a.strip('/'), 'index.html')), a
assert 'Explore <i class="xm-i">More Featured</i>' in sec and '<span>or</span>Go to' in sec
i = t.index(sec); assert t.rfind('class="rec on-crimson"', 0, i) > 0 and '<a class="pp"' in t[i + len(sec):i + len(sec) + 400], 'the section is not between Awards and the next project'
for s in re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', t, re.S): json.loads(s)
wr(pf, t); print('Home:', [(r[0], r[1]) for r in rep])
FO, FN = old['__feeds__'], new['__feeds__']; text = {}
for kind in ['md', 'files']:
    for rel in sorted(FN[kind]):
        if FO[kind].get(rel) != FN[kind][rel]: text[rel] = 'left as it is (a list of links, not content)'
print('text copies whose render differs:', text)   # the Markdown copies and llms files stay as they are
sm = rd(os.path.join(full, 'sitemap.xml'))
sm2 = re.sub(r'(<url><loc>' + re.escape(SITE + '/') + r'</loc><lastmod>)[0-9-]+(</lastmod>)', r'\g<1>2026-11-30\2', sm); assert sm2.count('2026-11-30') >= 1
wr(os.path.join(full, 'sitemap.xml'), sm2)
wr(os.path.join(full, 'version.txt'), f'Collaborative Architecture website\nversion {VERSION}\n'
   'patch on top of 2026-11-23-snippet1 (includes 2026-11-30-rotate1, 2026-11-27-forms1, 2026-11-27-mail1, 2026-11-26-gsc1, 2026-11-26-ahrefs1, '
   '2026-11-26-sectors1, 2026-11-25-seo4, 2026-11-24-seo3 and 2026-11-24-bing1)\n')

# ============================== 3. the upload folder: rotate1's, with this patch's files ==============================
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
dele = [l.strip() for l in open(os.path.join(prev, 'DELETE.txt')) if l.strip()] + [OLD['site-1'], OLD['site-7'], OLD['load']]
assert not any(os.path.exists(os.path.join(full, x)) for x in dele)
open(os.path.join(pd, 'DELETE.txt'), 'w', newline='\r\n').write('\n'.join(dele) + '\n')
shutil.copyfile(os.path.join(prev, 'indexnow-urls.txt'), os.path.join(pd, 'indexnow-urls.txt'))
shutil.copyfile(os.path.join(HERE, 'explore1', 'README-HOST.txt'), os.path.join(pd, 'README-HOST.txt'))
n = sum(len(fs) for _, _, fs in os.walk(up))
json.dump({'old': OLD, 'new': NEW, 'pages_compared': len(PAGES), 'home': rep, 'text': text}, open(os.path.join(out, 'explore1.json'), 'w'), indent=1)
print(n, 'files in the upload folder; assets', OLD, '->', NEW)
