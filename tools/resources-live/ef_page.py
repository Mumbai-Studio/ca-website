"""The public web page of the Ethical Framework (Resources > Ethical Framework), from the final document's sections
(ef-sections.json, taken from the same source as the PDF in the sign-in areas). Laid out like the site's Privacy policy page.
American English on the site: "towards" is written "toward"."""
import json, os, re, html
here = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(here, 'ef-sections.json'), encoding='utf-8'))
US = lambda t: re.sub(r'\b([Tt])owards\b', r'\1oward', t)
def block(b):
    b = US(b)
    m = re.match(r'<div class="cl"><span class="n">([\d.]+)</span><div><p><b>(.*?)</b></p>(.*)</div></div>$', b, re.S)
    if m: return f'<h3 class="ef-cl"><span class="mono">{m.group(1)}</span>{m.group(2)}</h3>{m.group(3)}'
    if b.startswith('<p class="close">'): return b.replace('<p class="close">', '<p class="ef-close dsp">')
    if re.fullmatch(r'<div class="mono so">[^<]*</div>', b): return '<p class="mono ef-so">' + b[len('<div class="mono so">'):-6] + '</p>'
    if b.startswith('<p class="disc">'): return b.replace('<p class="disc">', '<p class="ef-disc">')
    if b.startswith('<div class="mono so">'):
        so, rest = re.match(r'<div class="mono so">(.*?)</div><h3[^>]*>Document control</h3>(.*)$', b, re.S).groups()
        rows = re.findall(r'<div class="mono k">(.*?)</div><div>(.*?)</div>', rest)
        return (f'<p class="mono ef-so">{so}</p><h3 class="ef-cl ef-dc">Document control</h3><table><tbody>' +
                ''.join(f'<tr><th scope="row">{k}</th><td data-l="{k}">{v}</td></tr>' for k, v in rows) + '</tbody></table>')
    if b.startswith('<div class="endm">'):
        nm, *pl = re.findall(r'<div class="(?:disp nm|mono pl)">(.*?)</div>', b)
        return '<div class="ef-end"><p class="dsp ef-nm">' + nm + '</p>' + ''.join(f'<p class="mono">{x}</p>' for x in pl) + '</div>'
    return b
body = ('<section class="ph ef-ph" data-tone="light"><p class="mono ef-eb">Resources · Studio Policy · CA – ETHICS</p>'
        '<h1 class="dsp d-l">Ethical Framework for Project <span class="ef-g">Engagement &amp; Collaboration</span></h1>'
        '<p class="mono ef-tag">Responsible Practice | Meaningful Collaboration</p></section>\n')
for i, s in enumerate(S):
    n = s['n'].split('.')[0]
    body += (f'<section class="pol" data-tone="light" id="section-{n}"><div><h2 class="hd">{n}. {US(s["title"])}</h2></div>'
             f'<div class="pol-b">{"".join(block(b) for b in s["blocks"])}</div></section>\n')
body += '<p class="ef-back"><a class="back" href="/resources/">← Resources</a></p>'
assert 'class="disp' not in body and 'owards' not in body and '<div class="cl"' not in body and 'class="close"' not in body
CSS = """
/* Ethical Framework page: the site's Privacy policy layout */
.ph{padding:calc(var(--hdr) + clamp(48px,7vw,110px)) var(--gut) clamp(28px,3vw,44px)}
.d-l{font-size:clamp(35px,6.75vw,112px)}
.hd{font-family:var(--display);font-stretch:75%;font-weight:750;line-height:1.05;font-size:clamp(24px,2.4vw,38px);text-wrap:balance}
.pol{border-top:1px solid var(--line);margin-inline:var(--gut);padding:clamp(34px,4vw,64px) 0;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,2.4fr);gap:clamp(20px,4vw,70px)}
.pol .hd{margin:0}.pol-b{max-width:880px}.pol-b>*+*{margin-top:14px}.pol-b p,.pol-b li{font-size:16px;line-height:1.6}
.pol-b ul,.pol-b ol{padding-left:1.25em}.pol-b li+li{margin-top:6px}.pol-b a{text-decoration:underline;text-underline-offset:.15em}
.pol-b table{width:100%;border-collapse:collapse;font-size:14px;line-height:1.45}
.pol-b th,.pol-b td{text-align:left;vertical-align:top;padding:10px 14px 10px 0;border-bottom:1px solid var(--line)}
.pol-b th{font:500 11px/1.3 var(--mono);letter-spacing:.06em;text-transform:uppercase;color:var(--concrete)}
.ef-ph .d-l{max-width:13em;margin:0}.ef-g{color:var(--concrete)}
.ef-eb{color:var(--crimson);margin:0 0 clamp(16px,2vw,26px)}.ef-tag{color:var(--concrete);margin:clamp(18px,2vw,28px) 0 0}
.pol-b>.ef-cl{margin-top:26px}.pol-b>.ef-cl:first-child{margin-top:0}
.ef-cl{font:600 17px/1.4 var(--body);margin:0}.ef-cl .mono{color:var(--crimson);font-size:12px;letter-spacing:.07em;margin-right:12px;font-weight:500}
.pol-b .ef-close{font-size:clamp(26px,2.6vw,40px);line-height:.92;color:var(--crimson);margin:30px 0 30px;max-width:14em}
.ef-so{color:var(--concrete)}.ef-dc{margin-top:26px}
.ef-end{margin-top:46px;padding-top:18px;border-top:2px solid var(--ink)}.pol-b .ef-end p{margin:0}.pol-b .ef-nm{font-size:clamp(22px,2vw,28px);line-height:1;margin-bottom:10px}
.ef-end .mono{color:var(--concrete)}
.pol-b .ef-disc{font-size:13px;line-height:1.55;color:var(--concrete);margin-top:22px}
.ef-back{margin:clamp(30px,4vw,56px) var(--gut) clamp(50px,6vw,90px)}
@media(max-width:860px){.pol{grid-template-columns:1fr}}
@media(max-width:700px){.pol-b tr{display:block;padding:12px 0;border-bottom:1px solid var(--line)}.pol-b th,.pol-b td{display:block;border:0;padding:3px 0}.pol-b td[data-l]:before{content:none}}
@media(max-width:400px){.pol>*{min-width:0}}
"""
