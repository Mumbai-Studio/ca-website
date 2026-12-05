#!/usr/bin/env python3
"""Resources section, draft R1 for review (5 December 2026). Writes /home/claude/draft/index.html."""
import zipfile, re, html, os
OUT = '/home/claude/draft'
SRC = '/home/claude/build/ethics-src.docx'

# ---------- Ethical Framework text, exactly as in the studio's document ----------
x = zipfile.ZipFile(SRC).read('word/document.xml').decode('utf8')
paras = []
for p in re.findall(r'<w:p[ >].*?</w:p>', x, flags=re.S):
    t = html.unescape(''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', p))).strip()
    if t: paras.append((t, 'numPr' in p, '<w:b/>' in p))
e = html.escape
out, inlist = [], False
body = paras[3:]            # after the three title lines
end = next(i for i, (t, _, _) in enumerate(body) if t == 'COLLABORATIVE ARCHITECTURE')
tail = body[end + 1:]; body = body[:end]
for t, isl, b in body:
    if isl:
        if not inlist: out.append('<ul>'); inlist = True
        out.append(f'<li>{e(t)}</li>'); continue
    if inlist: out.append('</ul>'); inlist = False
    m = re.match(r'^(\d+)\.\s+(.*)$', t)
    m2 = re.match(r'^(\d+\.\d+)\s+(.*)$', t)
    if m2 and b: out.append(f'<h4><span>{m2.group(1)}</span>{e(m2.group(2))}</h4>')
    elif m and b: out.append(f'<h3 class="dsp"><span>{int(m.group(1)):02d}</span>{e(m.group(2))}</h3>')
    elif b: out.append(f'<p class="ef-c">{e(t)}</p>')
    else: out.append(f'<p>{e(t)}</p>')
if inlist: out.append('</ul>')
meta = tail[-1][0]
assert meta.count('collaborators, and project partners, as relevant') == 1
meta = meta.replace('collaborators, and project partners, as relevant', 'collaborators, and clients / project partners, as relevant')   # Mujib, 5 December 2026
rows = re.split(r'(?=Applicability:|Approval authority:|Review:)', meta)
out.append('<dl class="ef-m">' + ''.join(f'<div><dt>{e(r.split(":",1)[0])}</dt><dd>{e(r.split(":",1)[1].strip())}</dd></div>' for r in rows) + '</dl>')
ETHICS = '\n'.join(out)
assert ETHICS.count('<h3') == 10, ETHICS.count('<h3')

css = open(OUT + '/fonts/ca-fonts.css').read()
css = '\n'.join(l for l in css.split('\n') if 'archivo-latin-ext-standard-italic' not in l)
open(OUT + '/fonts/ca-fonts.css', 'w').write(css)

PAGE = open('/home/claude/build/page.html', encoding='utf8').read()
PAGE = PAGE.replace('<!--ETHICS-->', ETHICS)
open(OUT + '/index.html', 'w', encoding='utf8').write(PAGE)
print('index.html', len(PAGE))
