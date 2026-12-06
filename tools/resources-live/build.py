#!/usr/bin/env python3
"""Live package 2026-12-06-resources1: the Resources page and the public Collaborative Methods page, as new files only.

Nothing that is live today is changed or replaced: no page, script, stylesheet, picture or server file. The two pages are static
HTML with their own stylesheet and script (as /design-snippet/ is), they use the site's fonts and logo, and they follow the
site's Content-Security-Policy (no inline script). The restricted areas of Resources are not in this package: their sign-in is
not built, and the review draft's demonstration sign-in must never be uploaded.

Usage: build.py <resources-draft dir> <out dir>      (needs node, and Chromium through Playwright for the checks)"""
import sys, os, re, json, shutil, hashlib, subprocess, html
from html.parser import HTMLParser
draft, out = sys.argv[1:3]
here = os.path.dirname(os.path.abspath(__file__))
ORIGIN = 'https://collaborativearchitecture.com'; ORG = ORIGIN + '/#organization'; SITE = ORIGIN + '/#website'; TODAY = '2026-12-06'
rd = lambda p: open(p, encoding='utf-8').read()
def wr(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8', newline='\n').write(t)
h12 = lambda b: hashlib.sha256(b if isinstance(b, bytes) else b.encode('utf-8')).hexdigest()[:12]
def sub(t, a, b, n=1, what=''):
    c = t.count(a)
    if c != n: raise SystemExit(f'{what}: expected {n} of {a[:90]!r}, found {c}')
    return t.replace(a, b)
up = os.path.join(out, 'upload'); shutil.rmtree(up, ignore_errors=True); shutil.rmtree(os.path.join(out, 'work'), ignore_errors=True)

# ---------------------------------------------------------------- pictures
PICS = {'innovative': 'The Souk, Dubai Design Week', 'responsive': 'Urnes Stave Heritage Center', 'performative': 'BGRT Mumbai', 'collaborative': 'Cascadia, with J. MAYER H. und Partner',
        'pv-cantilevers': 'House of Cantilevers', 'pv-parallel': 'Parallel House', 'pv-bay': 'Apartment by the Bay',
        'cp-bgrt': 'Reflected Topography, BGRT Bengaluru', 'cp-millerknoll': 'MillerKnoll Experience Center', 'cp-stacked': 'Stacked Tectonics'}
from PIL import Image
SIZE = {}
for k in PICS:
    src = os.path.join(draft, 'img', 'cm', k + '.webp'); dst = os.path.join(up, 'img', 'resources', k + '.webp')
    os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(src, dst); SIZE[k] = Image.open(src).size
pic = lambda k: f'/img/resources/{k}.webp'

# ---------------------------------------------------------------- Collaborative Methods: the page's own markup, from the reviewed draft
cm = subprocess.run(['node', '-e', 'const m=require(process.argv[1]);process.stdout.write(m.page(function(){}));process.exit(0)', os.path.join(draft, 'cm.js')], capture_output=True, text=True, check=True).stdout
assert cm.startswith('<div class="cm">') and cm.count('<section') == 5, cm.count('<section')
cm = sub(cm, '<a class="back" href="#resources">← Resources</a>', '<a class="back" href="/resources/">← Resources</a>', 2, 'back links')
cm = sub(cm, '<a class="sbtn" href="#home" data-off>Contact the studio</a>', '<a class="sbtn" href="/contact/" data-studio="mumbai">Contact the studio</a>', 1, 'contact')
for k in ['innovative', 'responsive', 'performative', 'collaborative']:
    w, h = SIZE[k]
    cm = sub(cm, f'<img src="img/cm/{k}.webp" alt="{PICS[k]}">', f'<img src="{pic(k)}" alt="{PICS[k]}" width="{w}" height="{h}" loading="lazy" decoding="async">', 1, k)
SETS = {'pv': ['pv-cantilevers', 'pv-parallel', 'pv-bay'], 'cp': ['cp-bgrt', 'cp-millerknoll', 'cp-stacked']}
for key, ks in SETS.items():
    k = ks[0]; w, h = SIZE[k]
    cm = sub(cm, f'<img src="img/cm/{k}.webp" alt="{PICS[k]}">', f'<img data-pw="{key}" src="{pic(k)}" alt="{PICS[k]}" width="{w}" height="{h}" loading="lazy" decoding="async">', 1, k)
assert 'img/cm/' not in cm and 'href="#' not in cm and 'data-off' not in cm
# the contents list: plain links, so it works without the script
cm, n = re.subn(r'<button type="button" data-mj="(cm-\d)">(.*?)</button>', r'<a href="#\1">\2</a>', cm); assert n == 3, n

LAND = ('<section class="rs land" data-tone="ink,white" data-tonem="ink,ink"><div class="pa wh"><p class="mono sub" style="color:var(--crimson)">Resources</p>'
        '<h1 class="dsp ttl"><span class="ln"><span>How we build exceptional partnerships that advance design innovation</span></span></h1>'
        '<div class="intro"><p>This dedicated digital interface brings together Collaborative Architecture’s approach to building meaningful partnerships, fostering interdisciplinary collaboration, and delivering distinctively innovative projects. It provides a structured environment through which our shared processes, knowledge, and resources support the journey from initial engagement to project realization.</p>'
        '<p>Designed for our clients, consultants, collaborators, and internal teams, the platform provides access to relevant project information, professional resources and working documents. Each access level is tailored to the nature of the engagement and the requirements of the respective partnership.</p>'
        '<p>Access to this private resource environment is by authorization. To initiate the onboarding process and obtain the appropriate access credentials, please contact the Studio Coordinator.</p></div></div>'
        '<div class="pb cr"><span class="mono lab">Public</span><nav class="doors" aria-label="Public"><a href="/resources/collaborative-methods/">Collaborative Methods</a></nav><hr class="rule">'
        '<span class="mono lab">Restricted | Private access</span><nav class="doors" aria-label="Restricted"><a href="/resources/access/#client" rel="nofollow">Client Resources</a><a href="/resources/access/#consultant" rel="nofollow">Consultant Resources</a><a href="/resources/access/#studio" rel="nofollow">Studio Resources</a></nav></div></section>')

# ---------------------------------------------------------------- header and menu (the site's own, with its live addresses)
def chrome(l, r):
    cur = ' aria-current="page"'
    return (f'<header class="hdr" id="hdr" data-l="{l}" data-r="{r}" style="--hl:{"#fff" if l == "white" else "var(--ink)"};--hr:{"#fff" if r == "white" else "var(--ink)"}">'
            '<a class="brand" href="/" aria-label="Collaborative Architecture, home"><img src="/img/logo-224.png" alt="" width="72" height="72"><span>Collaborative<br>Architecture</span></a>'
            '<button type="button" class="menu-btn" id="menu-open" aria-expanded="false" aria-controls="menu" aria-label="Menu"><span class="brg" aria-hidden="true"><i></i><i></i><i></i></span></button></header>\n'
            '<div class="menu" id="menu" hidden role="dialog" aria-modal="true" aria-label="Menu"><div class="menu-bd" data-mx aria-hidden="true"></div><div class="menu-pn">'
            '<div class="menu-top"><span></span><button type="button" class="menu-x" data-mx>Close <span aria-hidden="true">×</span></button></div>'
            '<nav class="menu-links dsp" aria-label="Menu"><a href="/work/">Work</a><a href="/expertise/">Expertise</a><a href="/studio/">Studio</a><a href="/lab/">Collaborative Lab</a><a href="/awards/">Awards</a><a href="/news/">News</a>'
            f'<a href="/resources/"{cur}>Resources</a><a href="/contact/">Contact</a></nav>'
            '<ul class="menu-sec dsp"><li><a href="/contact/" data-studio="mumbai">Mumbai Studio</a></li><li><a href="/contact/" data-studio="riyadh">Riyadh Studio</a></li><li><a href="/lab/newsletters/">Subscribe to the Newsletter</a></li>'
            '<li><a href="https://www.linkedin.com/newsletters/collaborative-logs-7413949544054530048/" target="_blank" rel="noopener">The Collaborative Logs</a></li><li><a href="/news/press/">Media Hub</a></li><li><a href="/studio/#careers">Careers</a></li>'
            '<li><a href="https://www.instagram.com/collaborativearchitecture/" target="_blank" rel="noopener me">Instagram</a></li><li><a href="https://www.linkedin.com/company/collaborative-architecture/" target="_blank" rel="noopener me">LinkedIn</a></li></ul></div></div>')

# ---------------------------------------------------------------- stylesheet: the draft's rules, kept only where these two pages use them
page = rd(os.path.join(draft, 'page.html'))
css = '\n'.join(re.findall(r'<style>(.*?)</style>', page, re.S)) + '\n' + rd(os.path.join(draft, 'cm.css'))
css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
css = css.replace('.cm-toc button', '.cm-toc a')
css += ('\n.cm-toc a{text-decoration:none;color:inherit}'
        '\n.cm-end .sbtn{text-decoration:none}'
        '\n@media (prefers-reduced-motion:no-preference){html{scroll-behavior:smooth}}\n')
def rules(t):
    """top-level blocks of a stylesheet: (prelude, body)"""
    o = []; i = 0; n = len(t)
    while i < n:
        j = t.find('{', i)
        if j < 0: break
        pre = t[i:j].strip(); d = 1; k = j + 1
        while d: d += {'{': 1, '}': -1}.get(t[k], 0); k += 1
        o.append((pre, t[j + 1:k - 1])); i = k
    return o
DYN = r'\.(solid|hide|open|on|big|hl-pv|hl-cp|pre)\b'
def probe(sel):
    s = re.sub(r'::?[a-zA-Z-]+(\([^()]*\))?', '', sel); s = re.sub(DYN, '', s); s = re.sub(r'\[(data-l|data-r|aria-[a-z]+|hidden)[^\]]*\]', '', s)
    return s.strip()
def selectors(t, acc):
    for pre, body in rules(t):
        if pre.startswith('@media') or pre.startswith('@supports'): selectors(body, acc)
        elif not pre.startswith('@'): acc.extend(x.strip() for x in pre.split(','))
    return acc
def prune(t, used):
    o = []
    for pre, body in rules(t):
        if pre.startswith('@media') or pre.startswith('@supports'):
            inner = prune(body, used)
            if inner: o.append(pre + '{' + inner + '}')
        elif pre.startswith('@'): o.append(pre + '{' + body + '}')
        else:
            keep = [x.strip() for x in pre.split(',') if used.get(x.strip(), True)]
            if keep: o.append(','.join(keep) + '{' + body.strip() + '}')
    return '\n'.join(o)

# ---------------------------------------------------------------- script
SETJS = json.dumps({k: [[pic(x), PICS[x]] for x in v] for k, v in SETS.items()}, ensure_ascii=False)
js = sub(rd(os.path.join(here, 'resources.src.js')), '/*SETS*/{}/*END*/', SETJS, 1, 'sets')

# ---------------------------------------------------------------- pages
PAGES = {
  '/resources/': dict(body=LAND, tones=('ink', 'white'), crumbs=[('Resources', '/resources/')], title='Resources | Collaborative Architecture',
     desc='Resources from Collaborative Architecture: how the studio builds partnerships with clients, consultants and collaborators, and its Collaborative Methods.',
     h='Resources'),
  '/resources/collaborative-methods/': dict(body=cm, tones=('white', 'white'), crumbs=[('Resources', '/resources/'), ('Collaborative Methods', '/resources/collaborative-methods/')], title='Collaborative Methods | Collaborative Architecture',
     desc='Collaborative Methods: the research-led approach of Collaborative Architecture, its four principles and the mapping that takes a project beyond the brief.',
     h='Collaborative Methods'),
}
SHARE = '/img/share/collaborative-methods.jpg'
def head(path, p, cssf, jsf):
    url = ORIGIN + path; t, dsc = p['title'], p['desc']
    assert len(t) <= 60, (len(t), t); assert 140 <= len(dsc) <= 159, (len(dsc), dsc)
    graph = [{'@type': 'WebPage', '@id': url + '#webpage', 'url': url, 'name': t, 'description': dsc, 'inLanguage': 'en', 'isPartOf': {'@id': SITE}, 'about': {'@id': ORG}, 'publisher': {'@id': ORG},
              'breadcrumb': {'@id': url + '#breadcrumb'}, 'primaryImageOfPage': {'@type': 'ImageObject', 'url': ORIGIN + SHARE, 'width': 1200, 'height': 630}, 'dateModified': TODAY},
             {'@type': 'BreadcrumbList', '@id': url + '#breadcrumb', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': ORIGIN + '/'}] +
              [{'@type': 'ListItem', 'position': i + 2, 'name': n, 'item': ORIGIN + u} for i, (n, u) in enumerate(p['crumbs'])]},
             {'@type': 'Organization', '@id': ORG, 'name': 'Collaborative Architecture', 'url': ORIGIN + '/'}]
    e = lambda s: html.escape(s, quote=True)
    return ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
            '<meta name="generator" content="Custom built and designed">\n'
            f'<title>{e(t)}</title>\n<meta name="description" content="{e(dsc)}">\n<meta name="author" content="Collaborative Architecture">\n'
            '<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">\n'
            f'<link rel="canonical" href="{url}">\n<link rel="alternate" type="text/markdown" href="{path}index.md" title="Plain text for AI assistants">\n<meta name="theme-color" content="#A7182C">\n'
            f'<meta property="og:type" content="website"><meta property="og:site_name" content="Collaborative Architecture"><meta property="og:title" content="{e(t)}">\n'
            f'<meta property="og:description" content="{e(dsc)}">\n<meta property="og:url" content="{url}"><meta property="og:image" content="{ORIGIN}{SHARE}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">\n'
            '<link rel="icon" href="/favicon.ico" sizes="any"><link rel="apple-touch-icon" href="/apple-touch-icon.png">\n'
            '<link rel="preload" href="/fonts/archivo-latin-standard-normal.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="/fonts/instrument-sans-latin-standard-normal.woff2" as="font" type="font/woff2" crossorigin>\n'
            f'<link rel="stylesheet" href="/fonts/ca-fonts.css">\n<link rel="stylesheet" href="/{cssf}">\n<script src="/{jsf}" defer></script>\n'
            '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, separators=(',', ':')) + '</script>\n</head>')
def doc(path, p, cssf, jsf):
    return head(path, p, cssf, jsf) + '\n<body>\n<a class="skip" href="#main">Skip to the page</a>\n' + chrome(*p['tones']) + '\n<main id="main">\n' + p['body'] + '\n</main>\n</body></html>\n'

# ---------------------------------------------------------------- Markdown copies, for AI assistants (as the site's other pages have)
class MD(HTMLParser):
    def __init__(s): super().__init__(); s.o = []; s.buf = None; s.tag = None; s.skip = 0
    def handle_starttag(s, tag, a):
        a = dict(a)
        if tag in ('svg', 'header', 'button', 'noscript') or a.get('id') == 'menu' or 'cm-toc' in (a.get('class') or '') or 'cm-key' in (a.get('class') or '') or 'back' in (a.get('class') or '').split() or 'skip' in (a.get('class') or '').split(): s.skip += 1; s.skipt = getattr(s, 'skipt', []) + [tag]; return
        if s.skip:
            if tag not in ('br', 'img', 'hr', 'i', 'rect', 'path', 'circle', 'text', 'g', 'meta', 'link', 'input'): s.skipt.append(tag); s.skip += 1
            return
        if tag in ('h1', 'h2', 'h3', 'p', 'li', 'figcaption', 'span') and s.buf is None and (tag != 'span' or 'mono' in (a.get('class') or '')): s.buf = []; s.tag = tag
        elif tag == 'br' and s.buf is not None: s.buf.append(' ')
        elif tag == 'a' and s.buf is None and a.get('href', '').startswith('/'): s.buf = []; s.tag = 'a'; s.href = a['href']
    def handle_endtag(s, tag):
        if s.skip:
            if s.skipt and s.skipt[-1] == tag: s.skipt.pop(); s.skip -= 1
            return
        if s.buf is not None and tag == s.tag:
            t = re.sub(r'\s+', ' ', ''.join(s.buf)).strip(); k = s.tag; s.buf = None; s.tag = None
            if not t: return
            s.o.append({'h1': '# ', 'h2': '## ', 'h3': '### ', 'li': '- '}.get(k, '') + (f'[{t}]({ORIGIN}{s.href})' if k == 'a' else f'*{t}*' if k in ('figcaption', 'span') else t))
    def handle_data(s, d):
        if s.buf is not None and not s.skip: s.buf.append(d)
def markdown(path, p):
    m = MD(); m.feed(p['body']); o = []
    for x in m.o:
        if o and x.startswith('- ') and o[-1].startswith('- '): o[-1] += '\n' + x
        else: o.append(x)
    return '\n\n'.join(o) + f'\n\n---\n\nPage: {ORIGIN}{path}\nCollaborative Architecture, Mumbai and Riyadh: {ORIGIN}/\n'

def write(cssf, jsf):
    for path, p in PAGES.items():
        wr(os.path.join(up, path.strip('/'), 'index.html'), doc(path, p, cssf, jsf))
        wr(os.path.join(up, path.strip('/'), 'index.md'), markdown(path, p))
wr(os.path.join(out, 'work', 'all.css'), css); wr(os.path.join(out, 'work', 'selectors.json'), json.dumps(sorted(set(selectors(css, []))), ensure_ascii=False))
wr(os.path.join(out, 'work', 'probe.json'), json.dumps({s: probe(s) for s in set(selectors(css, []))}, ensure_ascii=False))
if len(sys.argv) > 3:   # second pass: the selectors the two pages use, measured in the browser
    used = json.load(open(sys.argv[3], encoding='utf-8')); css = prune(css, used)
css = '/* Resources and Collaborative Methods. No other page of the site loads this file. */\n' + css + '\n.skip{position:absolute;left:-9999px}.skip:focus{left:12px;top:12px;z-index:99;background:#fff;color:var(--ink);padding:10px 14px}\n'
cssf = f'assets/resources.{h12(css)}.css'; jsf = f'assets/resources.{h12(js)}.js'
wr(os.path.join(up, cssf), css); wr(os.path.join(up, jsf), js); write(cssf, jsf)

# ---------------------------------------------------------------- the restricted areas: one page, shown only as far as the server allows
src = rd(os.path.join(draft, 'page.html'))
i = src.index('function protocol() {'); j = src.index('function issue() {', i); proto = src[i:j]
proto = sub(proto, "if (!inside('studio')) { location.replace('#resources-studio'); return ''; }", "if (!inside('studio')) { go('studio'); return ''; }", 1, 'protocol gate')
proto = sub(proto, '<a class="back" href="#resources-studio">', '<a class="back" href="#studio">', 1, 'protocol back')
STATUS = ("R('00', 'In the system today', '<p>This page sets out the rules. Most of them are carried out by the system; a few are still done by hand.</p>"
    "<ul><li><b>Done by the system:</b> the Studio sign-in; issuing a code (04) with the invitation, the copy to the issuer and the notice to ' + COORD + ' (05); the 24 hours of a code and of the access it gives; the single automatic replacement of an unused code; the sign-in notice and the pause after five wrong attempts (06); the weekly report (07); download links of 15 minutes and three fetches, and the fingerprint check at every download (07B, 07C); the access register and ending access (08); the 12 months of records.</li>"
    "<li><b>Done by hand for now:</b> documents are placed on the server by the host, from files the studio has checked; there is no upload screen, no automatic malware scan and no weekly re-scan yet (07B). There is no Roles screen yet: the coordinator and the deputy are named by the principals, and any signed-in member of the studio can end a person’s access (03B, 08). The monthly check of web filters and the mail records (SPF, DKIM, DMARC) are the studio’s and the host’s tasks (07C).</li></ul>') +\n    ")
proto = sub(proto, "ttl('Access protocol: approvals and access codes') +\n    ", "ttl('Access protocol: approvals and access codes') +\n    " + STATUS, 1, 'protocol status')
assert 'resources-' not in proto and 'data-off' not in proto, [m.start() for m in re.finditer('resources-', proto)]
ajs = sub(rd(os.path.join(here, 'access.src.js')), '/*PROTOCOL*/', proto, 1, 'protocol')
acss = '\n'.join(re.findall(r'<style>(.*?)</style>', src, re.S)); acss = re.sub(r'/\*.*?\*/', '', acss, flags=re.S)
acss = ('/* Resources, the restricted areas. No other page of the site loads this file. */\n' + acss +
    '\n.skip{position:absolute;left:-9999px}.skip:focus{left:12px;top:12px;z-index:99;background:#fff;color:var(--ink);padding:10px 14px}'
    '\n.regw{overflow-x:auto;border-top:2px solid var(--ink);margin-bottom:10px}.reg{border-collapse:collapse;width:100%;min-width:900px;font-size:14.5px;line-height:1.45}'
    '\n.reg th{font:500 11px/1.4 var(--mono);letter-spacing:.07em;text-transform:uppercase;color:var(--concrete);text-align:left;padding:12px 14px 10px 0;border-bottom:1px solid var(--ink)}'
    '\n.reg td{vertical-align:top;padding:12px 14px 12px 0;border-bottom:1px solid var(--line)}.reg td span{color:var(--concrete)}.reg .box{white-space:nowrap}'
    '\n.ico .err,.pg>.err{margin:0;font-size:14.5px;line-height:1.5;padding:10px 12px;border:1.5px solid var(--crimson);color:var(--crimson)}.pg .who{margin-bottom:18px}'
    '\nbutton:disabled{opacity:.55;cursor:default}\n')
acssf = f'assets/resources-access.{h12(acss)}.css'; ajsf = f'assets/resources-access.{h12(ajs)}.js'
wr(os.path.join(up, acssf), acss); wr(os.path.join(up, ajsf), ajs)
AT = 'Resources: private access | Collaborative Architecture'
wr(os.path.join(up, 'resources', 'access', 'index.html'),
   '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
   '<meta name="generator" content="Custom built and designed">\n'
   f'<title>{AT}</title>\n<meta name="robots" content="noindex, nofollow">\n<meta name="theme-color" content="#A7182C">\n'
   '<link rel="icon" href="/favicon.ico" sizes="any"><link rel="apple-touch-icon" href="/apple-touch-icon.png">\n'
   '<link rel="preload" href="/fonts/archivo-latin-standard-normal.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="/fonts/instrument-sans-latin-standard-normal.woff2" as="font" type="font/woff2" crossorigin>\n'
   f'<link rel="stylesheet" href="/fonts/ca-fonts.css">\n<link rel="stylesheet" href="/{acssf}">\n<script src="/{jsf}" defer></script>\n<script src="/{ajsf}" defer></script>\n</head>\n<body>\n'
   '<a class="skip" href="#app">Skip to the page</a>\n' + chrome('ink', 'white') +
   '\n<main id="app" tabindex="-1"><noscript><section class="pg"><h1 class="dsp ttl">Private access</h1><p>This area needs JavaScript. For access, please write to enquiry@collaborativearchitecture.com.</p></section></noscript></main>\n'
   '<div class="toast" id="toast" role="status" hidden></div>\n</body></html>\n')
shutil.copyfile(os.path.join(here, 'server', 'resources.php'), os.path.join(up, 'api', 'resources.php')) if os.makedirs(os.path.join(up, 'api'), exist_ok=True) is None else None
print('access css', acssf, len(acss), '| access js', ajsf, len(ajs))
print('css', cssf, len(css), '| js', jsf, len(js), '| pages', [len(rd(os.path.join(up, p.strip('/'), 'index.html'))) for p in PAGES])
