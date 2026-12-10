#!/usr/bin/env python3
"""Project credits on phones (10 December 2026, from Mujib's marked sheet "web - mobile Consultant"): where a credit in the
credits block at the foot of a project page is a run-on list of "Name (role); Name (role); ...", phones show it as a tiered
list in the format of the Architects credit, one line per consultant: "Role | Name" ("Cost consultant" for cost).
Desktop and tablets keep the run-on line exactly as now. The facts table near the top of the page is not touched.
Usage: credits_patch.py <full copy of the site with the previous patch> <out dir>

The same words are in the page for every screen: on wide screens the role label is hidden; on phones the bracketed role and
the semicolon are hidden. Search engines read the names once, as now."""
import sys, os, re, glob, hashlib, json, html
base, out = sys.argv[1:3]
up = os.path.join(out, 'upload'); os.makedirs(up, exist_ok=True)
rd = lambda p: open(p, encoding='utf-8', newline='').read()
h12 = lambda t: hashlib.sha256(t.encode('utf-8')).hexdigest()[:12]
def wr(rel, t):
    p = os.path.join(up, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8', newline='').write(t)
def one(t, a, b, what):
    assert t.count(a) == 1, (what, t.count(a)); return t.replace(a, b)
LABEL = {'cost': 'Cost consultant'}
label = lambda r: LABEL.get(r, r[:1].upper() + r[1:])

home = rd(os.path.join(base, 'index.html'))
oldl = re.search(r'/assets/(load\.[0-9a-f]{12}\.js)', home).group(1)
oldc = re.search(r'/assets/(site-1\.[0-9a-f]{12}\.css)', home).group(1)
lt = rd(os.path.join(base, 'assets', oldl))
old7 = re.search(r'/assets/(site-7\.[0-9a-f]{12}\.js)', lt).group(1)

# 1. stylesheet: the label is hidden everywhere except phones; on phones the bracketed role and semicolon are hidden
css = rd(os.path.join(base, 'assets', oldc)); assert 'crc' not in css and '.crm' not in css
ADD = ('.credits .crm{display:none}'
       '@media(max-width:760px){.credits .crc{display:block}.credits .crc+.crc{margin-top:5px}'
       '.credits .crm{display:inline}.credits .crd{display:none}}')
css = css.rstrip('\n') + ADD + ('\n' if css.endswith('\n') else '')
newc = 'site-1.' + h12(css) + '.css'; wr('assets/' + newc, css)

# 2. site-7: the credits renderer splits a "Name (role); Name (role)" list into one span per consultant
t = rd(os.path.join(base, 'assets', old7)); assert 'caCred' not in t
FN = ('function caCred(f){const s=String(f??"");if(!/\\)\\s*;/.test(s))return"";const it=s.split(/;\\s*/);if(it.length<2)return"";'
      'const m=it.map(x=>x.match(/^\\s*(.+?)\\s*\\(([^()]+)\\)\\s*$/));if(m.some(x=>!x))return"";'
      'return m.map((x,i)=>{const r=x[2].trim(),l=r==="cost"?"Cost consultant":r.charAt(0).toUpperCase()+r.slice(1);'
      'return`<span class="crc"><span class="crm crk">${p(l)}</span><span class="crm"> | </span>${As(de(x[1]))}'
      '<span class="crd"> (${p(r)})</span>${i<m.length-1?\'<span class="crd">; </span>\':""}</span>`}).join("")}')
t = one(t, 'function caPick(){', FN + 'function caPick(){', 'helper')
t = one(t, '</span> | `:""}${As(de(S))}</span>`).join(""):As(de(f))', '</span> | `:""}${As(de(S))}</span>`).join(""):caCred(f)||As(de(f))', 'credits renderer')
new7 = 'site-7.' + h12(t) + '.js'; wr('assets/' + new7, t)

# 3. loader
lt = one(lt, '/assets/' + old7, '/assets/' + new7, 'loader'); newl = 'load.' + h12(lt) + '.js'; wr('assets/' + newl, lt)

# 4. pages: new names everywhere; the prerendered credits block of the affected project pages gets the same markup
ITEM = re.compile(r'^(.+?) \(([^()<>]+)\)$', re.S)
def recredit(dd):
    if not re.search(r'\)\s*;', dd): return None
    parts = re.split(r';\s*', dd)
    if len(parts) < 2: return None
    ms = [ITEM.match(x.strip()) for x in parts]
    if not all(ms): return None
    o = []
    for i, m in enumerate(ms):
        r = html.unescape(m.group(2)).strip()
        o.append('<span class="crc"><span class="crm crk">' + html.escape(label(r), quote=True).replace('&#x27;', '&#39;') + '</span><span class="crm"> | </span>'
                 + m.group(1) + '<span class="crd"> (' + m.group(2) + ')</span>' + ('<span class="crd">; </span>' if i < len(ms) - 1 else '') + '</span>')
    return ''.join(o)
pages = 0; changed = []
for p in sorted(glob.glob(os.path.join(base, '**', '*.html'), recursive=True)):
    rel = os.path.relpath(p, base).replace(os.sep, '/'); n = rd(p)
    if oldl not in n and oldc not in n: continue
    n = n.replace('/assets/' + oldl, '/assets/' + newl).replace('/assets/' + oldc, '/assets/' + newc)
    m = re.search(r'<dl class="credits"[^>]*>(.*?)</dl>', n, re.S)
    if m:
        blk = m.group(1)
        def sub(mm):
            r = recredit(mm.group(2)); return mm.group(0) if r is None else mm.group(1) + r + mm.group(3)
        nb = re.sub(r'(<dd>)(.*?)(</dd>)', sub, blk, flags=re.S)
        if nb != blk: n = n[:m.start(1)] + nb + n[m.end(1):]; changed.append(rel)
    wr(rel, n); pages += 1

vt = rd(os.path.join(base, 'version.txt')).split('\n')
json.dump({'old': [oldc, old7, oldl], 'new': [newc, new7, newl], 'pages': pages, 'credits_changed': changed}, open(os.path.join(out, 'credits-patch.json'), 'w'), indent=1)
print(newc, new7, newl, pages, 'pages; credits changed on:', changed)
