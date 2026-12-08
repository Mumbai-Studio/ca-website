"""Ethical Framework for Project Engagement & Collaboration, to the CA document standard, with automatic pagination."""
import sys, re, zipfile, html, asyncio, pathlib
K = sys.argv[1]; B = pathlib.Path('/home/claude/ef')
src = open(K + '/examples/build_vol2.py').read()
src = src[:src.index('def body_page')].replace('import vol2_content as V\n', '').replace('B = pathlib.Path(sys.argv[1])\nTPL = pathlib.Path(sys.argv[2]).read_text()\n', '')
TPL = (B / 'template.html').read_text()
exec(src.replace('LIMIT = 990','LIMIT = 990'))
CODE = "CA – ETHICS"; WEB = "https://www.collaborativearchitecture.com"
TITLE = "Ethical Framework for Project Engagement & Collaboration"

x = zipfile.ZipFile('/home/claude/build/ethics-src.docx').read('word/document.xml').decode('utf8')
paras = []
for p in re.findall(r'<w:p[ >].*?</w:p>', x, flags=re.S):
    t = html.unescape(''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', p))).strip()
    if t: paras.append((t.replace("'", "’"), 'numPr' in p, '<w:b/>' in p))
body = paras[3:]; end = next(i for i, (t, _, _) in enumerate(body) if t == 'COLLABORATIVE ARCHITECTURE'); tail = body[end + 1:]; body = body[:end]
e = html.escape
secs = []; cur = None; clause = None; items = []
def flush_items():
    global items
    if items:
        u = '<ul class="b">' + ''.join(f'<li>{e(i)}</li>' for i in items) + '</ul>'; items = []
        add(u, glue=True)
def add(h, glue=False):
    global clause
    if clause is not None: clause[2].append(h)
    elif glue and cur['blocks']: cur['blocks'][-1] += h
    else: cur['blocks'].append(h)
def flush_clause():
    global clause
    if clause is not None:
        n, t, parts = clause; clause = None
        cur['blocks'].append(f'<div class="cl"><span class="n">{n}</span><div><p><b>{e(t)}</b></p>{"".join(parts)}</div></div>')
for t, isl, b in body:
    if isl: items.append(t); continue
    flush_items()
    m2 = re.match(r'^(\d+\.\d+)\s+(.*)$', t); m = re.match(r'^(\d+)\.\s+(.*)$', t)
    if b and m2: flush_clause(); clause = (m2.group(1), m2.group(2), [])
    elif b and m:
        flush_clause(); cur = {'n': m.group(1) + '.0', 'title': e(m.group(2).title().replace(' And ', ' and ').replace(' Towards ', ' towards ').replace(' The ', ' the ').replace(' Within ', ' within ').replace(' Of ', ' of ')), 'blocks': [], 'annex': False}; secs.append(cur)
    elif b: add(f'<p class="close">{e(t)}</p>')
    else: add(f'<p>{e(t)}</p>')
flush_items(); flush_clause()
assert len(secs) == 10, len(secs)
# Child labor, forced labor and modern slavery (Mujib, 8 December 2026): clause 4.7 and a question in the 8.0 review list
assert secs[3]['n'] == '4.0' and secs[7]['n'] == '8.0'
secs[3]['blocks'].append('<div class="cl"><span class="n">4.7</span><div><p><b>Child Labor, Forced Labor and Modern Slavery</b></p>'
 '<p>We have zero tolerance for child labor, forced or compulsory labor, bonded labor, human trafficking, and every other form of modern slavery, within the studio, in our projects, and in our supply chains.</p>'
 '<p>We require our consultants, contractors, suppliers, and other partners to meet the same standard, including in the sourcing and manufacture of the materials and products we specify, to comply with the labor and human rights laws where they work, and to expect the same of their own suppliers.</p>'
 '<p>We will not knowingly work with any party involved in such practices. Where a concern arises, we raise it with those concerned; if it is not promptly remedied, we suspend or end the engagement.</p></div></div>')
_q = '<li>Does the project respect human dignity, cultural integrity, and environmental responsibility?</li>'
_i = [k for k, x in enumerate(secs[7]['blocks']) if _q in x]; assert len(_i) == 1, _i
secs[7]['blocks'][_i[0]] = secs[7]['blocks'][_i[0]].replace(_q, _q + '<li>Are we satisfied that no child labor, forced labor, human trafficking, or other form of modern slavery is involved in the project, its supply chain, or the work of those we would engage?</li>')
# American English throughout (8 December 2026): "towards" is written "toward"
for _s in secs:
    _s['title'] = re.sub(r'\b([Tt])owards\b', r'\1oward', _s['title']); _s['blocks'] = [re.sub(r'\b([Tt])owards\b', r'\1oward', x) for x in _s['blocks']]
assert tail[-1][0].count('collaborators, and project partners, as relevant') == 1
tail[-1] = (tail[-1][0].replace('collaborators, and project partners, as relevant', 'collaborators, and clients / project partners, as relevant'),) + tail[-1][1:]
meta = re.split(r'(?=Applicability:|Approval authority:|Review:)', tail[-1][0])
kv = '<div class="kv" style="grid-template-columns:200px 1fr">' + ''.join(f'<div class="mono k">{e(r.split(":",1)[0])}</div><div>{e(r.split(":",1)[1].strip())}</div>' for r in meta) + '</div>'
secs[-1]['blocks'].append('<div class="mono so">Collaborative Architecture · ' + e(tail[0][0]) + '</div><h3 style="margin-top:26px">Document control</h3>' + kv)
# The document closes with the studio's name (Mujib, 6 December 2026): an ethical commitment from the studio, read by clients and partners, not signed by them.
secs[-1]['blocks'].append('<div class="endm"><div class="disp nm">Mujib Ahmed + Lalita Tharani</div><div class="mono pl">Principals and Co-founders</div><div class="mono pl">Collaborative Architecture · Mumbai · Riyadh</div></div>')
EXTRA_CSS += """
p.close{font-family:"Archivo",sans-serif;font-stretch:62%;font-weight:800;text-transform:uppercase;font-size:30px;line-height:.92;color:var(--crimson);margin:22px 0 26px;max-width:14em}
.so{color:var(--concrete);margin-top:8px}
footer.sig.fo{justify-content:flex-end}
.endm{margin-top:54px;padding-top:18px;border-top:2px solid var(--ink)}.endm .nm{font-size:24px;line-height:1;color:var(--ink)}.endm .pl{color:var(--concrete);margin-top:8px}.endm .pl+.pl{margin-top:3px}
"""
def body_page(content, right, folio):
    return (f'<section class="page">\n<header class="rh mono">{LOCK}<span class="r">{right}</span></header>\n'
            f'<main>{"".join(content)}</main>\n<footer class="sig mono fo"><div class="folio">{folio:02d}</div></footer>\n</section>')
def field(k, mt=None):
    st = f' style="margin-top:{mt}px"' if mt else ""
    return f'<div class="field"{st}><span class="mono k">{k}</span><span class="v"></span></div>'
(pages, rep), = asyncio.run(paginate([secs])); print('pages', len(pages), rep)
# Sections 8 and 9 share a page (Mujib, 5 December 2026): the gap above 9.0 is 22 px in place of 34 px so the page ends above y 1010.
_k = 0
for _p in pages:
    for _i, _b in enumerate(_p):
        if '<div class="sec next"><div class="mono eb">Section 9.0' in _b:
            _p[_i] = _b.replace('<div class="sec next"><div class="mono eb">Section 9.0', '<div class="sec next" style="margin-top:22px"><div class="mono eb">Section 9.0'); _k += 1
assert _k == 1, _k
P = [f'''<section class="page cover">
<a href="{WEB}" class="lock"><img src="logo.png" alt=""><span class="t">Collaborative<br>Architecture</span></a>
<div class="mono code">{CODE}<br>Studio Policy</div>
<h1 class="disp">Ethical<br>Framework<br>for Project<br><span>Engagement &amp;<br>Collaboration</span></h1>
<div class="mono sub">Responsible Practice | Meaningful Collaboration</div>
<div class="hr"></div>
<div class="mono princ"><span>Innovative</span><span>Responsive</span><span>Performative</span><span>Collaborative</span></div>
</section>''',
'''<section class="page quote">
<div class="disp mark">&ldquo;</div>
<div class="disp q">Our projects evolve out of a meaningful convergence of <i>people, places, culture, climate, ecology</i> and <i>economics.</i></div>
<div class="mono att">Collaborative Architecture</div>
</section>''']
for pg in pages: P.append(('body', pg, CODE))
P.append(re.search(r'<section class="page last">.*?</section>', TPL, re.S).group(0))
out = [body_page(x[1], x[2], i + 1) if isinstance(x, tuple) else x for i, x in enumerate(P)]
(B / 'ef.html').write_text(f'<!DOCTYPE html>\n<html lang="en-US"><head><meta charset="utf-8"><title>{e(TITLE)}</title>\n<link rel="stylesheet" href="ca-document.css"><style>{EXTRA_CSS}</style></head><body>\n' + '\n'.join(out) + '\n</body></html>')
print('total pages', len(out))
