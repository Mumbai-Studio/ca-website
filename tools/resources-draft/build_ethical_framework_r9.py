"""Ethical Framework for Project Engagement & Collaboration, to the CA document standard, with automatic pagination."""
import os
import sys, re, zipfile, html, asyncio, pathlib
K = sys.argv[1]; B = pathlib.Path('/home/claude/ef')
src = open(K + '/examples/build_vol2.py').read()
src = src[:src.index('def body_page')].replace('import vol2_content as V\n', '').replace('B = pathlib.Path(sys.argv[1])\nTPL = pathlib.Path(sys.argv[2]).read_text()\n', '')
TPL = (B / 'template.html').read_text()
exec(src.replace('LIMIT = 990','LIMIT = 990'))
CODE = "CA – ETHICS"; WEB = "https://www.collaborativearchitecture.com"
TITLE = "Ethical Framework for Project Engagement & Collaboration"

# Text: the revised framework (Revised 1a, 8 December 2026), with Mujib's two markups: 4.7 "has zero tolerance for",
# and the Document control table deleted. American English: "programme" (a time plan) reads "schedule".
import json as _json
C = _json.load(open('' + os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ethical-framework-r9-content.json') + '', encoding='utf-8')); secs = C['secs']
assert len(secs) == 10, len(secs)
secs[-1]['blocks'].append('<div class="mono so">Collaborative Architecture · Research / Design / Collaboration</div>')
secs[-1]['blocks'].append('<div class="endm"><div class="disp nm">Mujib Ahmed + Lalita Tharani</div><div class="mono pl">Principals and Co-founders</div><div class="mono pl">Collaborative Architecture · Mumbai · Riyadh</div></div>')
secs[-1]['blocks'].append('<p class="disc">This Framework expresses the Studio’s policy commitments. It does not, by itself, amend or replace any executed appointment, consultancy, employment, or collaboration agreement, nor does it create contractual rights for third parties. The interpretation and application of the Framework remain subject to applicable law and the terms of the relevant agreement.</p>')
e = html.escape
EXTRA_CSS += """
.disc{font-size:11px;line-height:1.5;color:var(--concrete);margin-top:20px;max-width:62em}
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
assert _k <= 1, _k   # applies only when 8.0 and 9.0 share a page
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
