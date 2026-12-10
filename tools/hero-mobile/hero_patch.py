#!/usr/bin/env python3
"""Home hero on phones (10 December 2026, from Mujib's marked sheet "web - mobile homepage"): for all three captions,
the caption and its mono line come first, moved down to sit just above the bottom row (icons, project name, Scroll);
the studio paragraph comes in the next slide, in the same place, and stays for the time the text holds on the site today
(two slides), then leaves with the same fade. Desktop and every other animation, transition and the caption draw are unchanged.
Usage: hero_patch.py <full copy of the live site> <out dir> <version name> <previous version name>

What changes:
  site-1.*.css  - rules for screens up to 760 px wide only (the site's existing phone breakpoint for the hero)
  site-7.*.js   - the paragraph gets its own span; one class marks the second slide; on phones the text clears one slide later
  load.*.js     - names the new site-7
  every page    - the new stylesheet and loader names; Home also wraps the paragraph in its span (same text)
  version.txt"""
import sys, os, re, glob, hashlib, json
base, out, VER, PREV = sys.argv[1:5]
up = os.path.join(out, 'upload'); os.makedirs(up, exist_ok=True)
rd = lambda p: open(p, encoding='utf-8', newline='').read()
h12 = lambda t: hashlib.sha256(t.encode('utf-8')).hexdigest()[:12]
def wr(rel, t):
    p = os.path.join(up, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8', newline='').write(t)
def one(t, a, b, what):
    assert t.count(a) == 1, (what, t.count(a)); return t.replace(a, b)
def only(pat):
    g = glob.glob(os.path.join(base, 'assets', pat)); return g

# which site-7 and stylesheet the pages use now
home = rd(os.path.join(base, 'index.html'))
oldl = re.search(r'/assets/(load\.[0-9a-f]{12}\.js)', home).group(1)
oldc = re.search(r'/assets/(site-1\.[0-9a-f]{12}\.css)', home).group(1)
lt = rd(os.path.join(base, 'assets', oldl))
old7 = re.search(r'/assets/(site-7\.[0-9a-f]{12}\.js)', lt).group(1)

# 1. stylesheet: phones only, appended so it follows the rules it refines.
# The paragraph's slide-in starts while the caption is fading (HAND after the fade begins), so the text hands over without a
# blank pause; the paragraph and the mono line are kept on their own layers so their transitions start on the first frame.
HAND = os.environ.get('HERO_HAND', '.6s')
css = rd(os.path.join(base, 'assets', oldc))
assert 'hero-s' not in css and 'hp2' not in css
PHONE = ('@media(max-width:760px){'
         '.hero .def{position:relative}'
         '.hero .def .hero-k{margin-bottom:0;transition:opacity 1.2s ease;will-change:opacity}'
         '.hero .def .hero-s{position:absolute;left:0;right:0;bottom:0;opacity:0;transform:translate(-40px);pointer-events:none;will-change:opacity,transform}'
         '.hero.hp2 h1{opacity:0;pointer-events:none}'
         '.hero.hp2 .def .hero-k{opacity:0}'
         '.hero.hp2 .def .hero-s{opacity:1;transform:none;transition:opacity 1.2s var(--ease2) ' + HAND + ',transform 1.2s var(--ease2) ' + HAND + '}'
         '.cap .hero .def .hero-s{position:static;opacity:1;transform:none}}')
css = css.rstrip('\n') + PHONE + ('\n' if css.endswith('\n') else '')
newc = 'site-1.' + h12(css) + '.css'; wr('assets/' + newc, css)

# 2. site-7
t = rd(os.path.join(base, 'assets', old7))
assert 'hero-s' not in t and 'hp2' not in t
t = one(t, '</span>${p(C.heroSentence)}</p>', '</span><span class="hero-s">${p(C.heroSentence)}</span></p>', 'paragraph span')
# the settle moment is noted, so on phones the paragraph waits for a picture change at least 3 s after the caption settled
# (on a first visit that is always the first change, 3.7 s or more after; after a return to the top it keeps the caption from
# leaving just as it has come in)
t = one(t, 'const o=0,n=()=>{i=setTimeout(()=>e.classList.add("settled"),1500)}',
        'const o=0,n=()=>{e._hp=0,e._st=0,i=setTimeout(()=>{e.classList.add("settled"),e._st=Date.now()},1500)}', 'settle time')
# desktop and tablets: the text clears at the second change, as now. Phones: paragraph at the change above, cleared two changes later
t = one(t, '++d===2&&e.classList.add("clear")',
        '++d,matchMedia("(max-width:760px)").matches?(!e._hp&&e._st&&Date.now()-e._st>3e3&&(e._hp=d,e.classList.add("hp2")),'
        'e._hp&&d===e._hp+2&&e.classList.add("clear")):d===2&&e.classList.add("clear")', 'slide count')
t = one(t, 'e.classList.remove("settled","clear")', 'e.classList.remove("settled","clear","hp2")', 'back at the top')
new7 = 'site-7.' + h12(t) + '.js'; wr('assets/' + new7, t)

# 3. loader
lt = one(lt, '/assets/' + old7, '/assets/' + new7, 'loader'); newl = 'load.' + h12(lt) + '.js'; wr('assets/' + newl, lt)

# 4. pages
pages = 0; skipped = []
NS_A = '.hero .def,.hero .bg:first-child,.ppq{opacity:1!important;transform:none!important}'
NS_B = NS_A + '.hero .def .hero-s{position:static!important;opacity:1!important;transform:none!important}'
for p in sorted(glob.glob(os.path.join(base, '**', '*.html'), recursive=True)):
    rel = os.path.relpath(p, base).replace(os.sep, '/'); n = rd(p)
    if oldl not in n and oldc not in n: skipped.append(rel); continue
    assert n.count('/assets/' + oldl) == 1 and n.count('/assets/' + oldc) == 1, rel
    n = n.replace('/assets/' + oldl, '/assets/' + newl).replace('/assets/' + oldc, '/assets/' + newc)
    if rel == 'index.html':
        m = re.search(r'(<p class="def"><span class="hero-k">[^<]*</span>)([^<]+)(</p>)', n); assert m and n.count('<p class="def">') == 1
        n = n[:m.start()] + m.group(1) + '<span class="hero-s">' + m.group(2) + '</span>' + m.group(3) + n[m.end():]
        n = one(n, NS_A, NS_B, 'noscript')
    wr(rel, n); pages += 1

vt = rd(os.path.join(base, 'version.txt')).split('\n')
vt[1] = 'version ' + VER
vt[2:] = ['patch on top of ' + PREV + ' (Home on phones: the caption and its line come first, low above the bottom row; the studio paragraph follows in the next slide)']
wr('version.txt', '\n'.join(vt) + '\n')
json.dump({'old': [oldc, old7, oldl], 'new': [newc, new7, newl], 'pages': pages, 'skipped': skipped}, open(os.path.join(out, 'hero-patch.json'), 'w'), indent=1)
print(newc, new7, newl, pages, 'pages; not touched:', len(skipped), skipped[:6])
