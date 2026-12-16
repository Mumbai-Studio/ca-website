#!/usr/bin/env python3
"""Public web pages of the studio policies (Resources > Ethical Framework, Resources > Sustainability Framework), read from the
issued Word files (CA – POL – VOL I and VOL IIA), laid out like the site's Privacy policy page.

Web format (16 December 2026): no cover, no quote page after the cover and no back page; those stay in the downloadable PDF.
The Related document index and the document index link to the documents through the Resources sign-in (passkey), never to a
file: /resources/access/#doc-<id>. American English on the site.

Usage: import policy_pages; policy_pages.build('ef.docx', 'ethics') -> dict(body=html, md=markdown, title=..., code=...)"""
import re, html, docx
from docx.table import Table
from docx.text.paragraph import Paragraph

CRIMSON, INK, GREY = 'A7182C', '16161A', '66666C'
VOL = {'CA – POL – VOL I': 'ethics', 'CA – POL – VOL IIA': 'sustain', 'CA – POL – VOL IIB': 'sustain-forms',
       'CA – POL – VOL IIIA': 'supplier', 'CA – POL – VOL IIIB': 'supplier-forms'}
GATE = '/resources/access/#doc-'

# American English on the site; proper names keep their own spelling
US_WORDS = [(r'\b([Tt])owards\b', r'\1oward'), (r'\b([Nn])eighbourhood', r'\1eighborhood'), (r'\b([Nn])eighbour', r'\1eighbor'),
            (r'\b([Ff])avour', r'\1avor'), (r'\b([Bb])ehaviour', r'\1ehavior'), (r'\b([Cc])olour', r'\1olor'), (r'\b([Ll])abour', r'\1abor'),
            (r'\b([Pp])rogramme', r'\1rogram'), (r'\bmetres?\b', lambda m: m.group(0).replace('metre', 'meter')),
            (r'\b([Cc])entred\b', r'\1entered'), (r'\b([Cc])entre', r'\1enter'), (r'\b([Oo])rganis', r'\1rganiz'), (r'\b([Rr])ecognis', r'\1ecogniz'), (r'\b([Cc])atalogue', r'\1atalog'),
            (r'\b([Mm])odell', r'\1odel'), (r'\b([Tt])onnes?\b', lambda m: m.group(0)), (r'\b([Ll])icence\b', r'\1icense'), (r'\b([Dd])efence', r'\1efense'),
            (r'\b([Pp])ractis(e|es|ed|ing)\b', r'\1ractic\2'), (r'\b([Cc])hannell(ed|ing)\b', r'\1hannel\2')]
KEEP = ['Al Fahidi Historical Neighbourhood', 'Environment Programme', 'UN Environment Programme', 'Development Programme', 'Labour Codes', 'Regulating Labour Relations']
CHANGED = []
def us(t):
    keep = {}
    for i, k in enumerate(KEEP):
        if k in t: tok = f'\x00{i}\x00'; keep[tok] = k; t = t.replace(k, tok)
    o = t
    for a, b in US_WORDS: t = re.sub(a, b, t)
    if t != o:
        for w0, w1 in zip(re.findall(r'\w+', o), re.findall(r'\w+', t)):
            if w0 != w1: CHANGED.append((w0, w1))
    for tok, k in keep.items(): t = t.replace(tok, k)
    return t

def items(d):
    for c in d.element.body.iterchildren():
        tag = c.tag.split('}')[1]
        if tag == 'p': yield Paragraph(c, d)
        elif tag == 'tbl': yield Table(c, d)

def runs(p):
    return [r for r in p.runs if r.text]
def fmt(p):
    r = [x for x in p.runs if x.text.strip()]
    if not r: return None
    f = r[0].font
    return dict(size=f.size.pt if f.size else None, color=str(f.color.rgb) if f.color is not None and f.color.type is not None else None, font=f.name or '')
def esc(t): return html.escape(t, quote=False)
def rich(p):
    """a paragraph's text as HTML: grey runs in a display quote become the grey span, everything else plain"""
    out = ''
    for r in runs(p):
        t = esc(us(r.text)).replace('\n', ' ')
        out += t
    return re.sub(r'\s+', ' ', out).strip()

def gate_link(vol, label):
    i = VOL.get(vol)
    return f'<a href="{GATE}{i}" rel="nofollow" class="gw">{label}</a>' if i else label

def cell_text(c):
    return [us(p.text.strip()) for p in c.paragraphs if p.text.strip()]

def table_html(t, kind=''):
    rows = []
    for r in t.rows:
        cells = []
        for c in r.cells:
            if cells and cells[-1][0] is c._tc: continue
            cells.append((c._tc, c))
        rows.append([c for _, c in cells])
    def mono(c):
        r = [x for p in c.paragraphs for x in p.runs if x.text.strip()]
        return bool(r) and 'Mono' in (r[0].font.name or '')
    if not all(mono(c) for c in rows[0] if cell_text(c)):   # no heading row (Document control): labels down the first column
        h = '<table><tbody>' + ''.join('<tr><th scope="row">' + esc(' '.join(cell_text(r[0]))) + '</th>' + ''.join(f'<td>{esc(" ".join(cell_text(c)))}</td>' for c in r[1:]) + '</tr>' for r in rows) + '</tbody></table>'
        return h, ''.join('- ' + ' '.join(cell_text(r[0])) + ': ' + ' '.join(' '.join(cell_text(c)) for c in r[1:]) + '\n' for r in rows)
    head = [' '.join(cell_text(c)) for c in rows[0]]
    body = rows[1:]
    # the documents' index tables: volume, document (+ "This document"), relevance
    if head and head[0].lower().startswith(('volume',)):
        split = False; rows_h = ''; md_rows = ''
        for r in body:
            vals = [cell_text(c) for c in r]
            vol = vals[0][0] if vals[0] else ''
            if ' · ' in vol and len(head) == 2:   # "CA – POL – VOL I · Ethical Framework" in one cell
                v, name = vol.split(' · ', 1); vol = v; vals[0] = [v]; vals.insert(1, [name]); split = True
            name = ' '.join(x for x in vals[1] if x != 'This document') if len(vals) > 1 else ''
            name = re.sub(r'This document$', '', name).strip()
            this = any('This document' in x for x in (vals[1] if len(vals) > 1 else []))
            rest = [' '.join(v) for v in vals[2:]]
            doc = (esc(name) + ' <span class="mono pol-this">This document</span>') if this else gate_link(vol, esc(name))
            rows_h += f'<tr><td class="mono">{esc(vol)}</td><td>{doc}</td>' + ''.join(f'<td>{esc(x)}</td>' for x in rest) + '</tr>'
            md_rows += '| ' + ' | '.join([vol, name + (' (this document)' if this else f' ([restricted, by passkey](https://collaborativearchitecture.com{GATE}{VOL.get(vol, "")}))')] + rest) + ' |\n'
        if split: head = ['Volume', 'Document'] + head[1:]
        h = '<table class="pol-ix"><thead><tr>' + ''.join(f'<th scope="col">{esc(x)}</th>' for x in head) + '</tr></thead><tbody>' + rows_h
        md = '| ' + ' | '.join(head) + ' |\n|' + '---|' * len(head) + '\n' + md_rows
        return h + '</tbody></table>', md
    h = '<table><thead><tr>' + ''.join(f'<th scope="col">{esc(x)}</th>' for x in head) + '</tr></thead><tbody>'
    md = '| ' + ' | '.join(head) + ' |\n|' + '---|' * len(head) + '\n'
    for r in body:
        vals = [' '.join(cell_text(c)) for c in r]
        if len(vals) < len(head): vals += [''] * (len(head) - len(vals))
        h += '<tr>' + ''.join((f'<th scope="row" class="pol-rh">{esc(v)}</th>' if i == 0 else f'<td data-l="{esc(head[i])}">{esc(v)}</td>') for i, v in enumerate(vals)) + '</tr>'
        md += '| ' + ' | '.join(vals) + ' |\n'
    return h + '</tbody></table>', md

def build(path, docid):
    CHANGED.clear()
    d = docx.Document(path)
    seq = list(items(d))
    title = code = eyebrow_tag = ''
    sections = []; cur = None; pending_quote = []; ulist = None; contents = None
    # cover: first table has the code; the large white display paragraph is the title; the small mono white paragraph its tag
    started = False; quote_seen = 0
    for x in seq:
        if isinstance(x, Table):
            txt = [' / '.join(cell_text(c)) for c in x.rows[0].cells]
            if not started:
                for t in txt:
                    m = re.search(r'CA – POL – VOL [IVX]+[AB]?', t)
                    if m: code = m.group(0)
                continue
            if txt and txt[0].startswith('Mumbai Studio'): break   # the back page
            if ' '.join(cell_text(x.rows[0].cells[0])).lower() == 'ref': contents = True; continue   # contents with page numbers: becomes the page's own list
            if cur is None: continue
            ulist = None
            if len(x.rows) == 1 and len(x.columns) == 1:   # the principals' sign-off box
                lines = cell_text(x.rows[0].cells[0])
                cur['b'].append(('end', lines)); continue
            first = ' '.join(cell_text(x.rows[0].cells[0])).lower()
            if first == 'ref':   # contents with page numbers: becomes the page's own list of sections
                contents = True; continue
            if all(not ' '.join(cell_text(c)) for r in x.rows for c in r.cells[1:]):   # a table to be filled in (names, dates): kept as a list of its labels
                cur['b'].append(('fill', [' '.join(cell_text(r.cells[0])) for r in x.rows])); continue
            h, md = table_html(x); cur['b'].append(('table', h, md)); continue
        f = fmt(x); t = x.text.strip()
        if not t or f is None: continue
        size, color, font = f['size'], f['color'], f['font']
        if not started:
            if color == 'FFFFFF' and size and size > 40 and not t.startswith('“') and not title:
                title = re.sub(r'\s+', ' ', t); continue
            if color == 'FFFFFF' and 'Mono' in font and '|' in t and not eyebrow_tag: eyebrow_tag = t; continue
            if color == 'FFFFFF' and size and size >= 200: quote_seen += 1; continue   # the quote page after the cover
            if color == 'FFFFFF': continue
            started = True
        if color == 'FFFFFF' and size and size >= 200: pending_quote = []; continue          # an inner quote page: its quote mark
        if color == 'FFFFFF' and size and size > 30: pending_quote.append(x); continue
        if color == 'FFFFFF' and 'Mono' in font:
            if t.lower().startswith('follow the studios'): break
            continue
        if x.style.name == 'Heading 1':
            n, _, name = t.partition('\t')
            if not name: n, name = '', t
            if name == 'Contents': continue
            cur = {'n': n.strip(), 't': us(name.strip()), 'b': []}; sections.append(cur); ulist = None
            if pending_quote:
                cur['b'].append(('quote', pending_quote)); pending_quote = []
            continue
        if cur is None: continue
        if 'Mono' in font and size and size <= 7.5 and color == CRIMSON: continue        # "Section 1.0" eyebrows
        if 'Mono' in font and color == GREY: cur['b'].append(('so', us(t))); ulist = None; continue
        if x.style.name == 'List Paragraph':
            if ulist is None: ulist = []; cur['b'].append(('ul', ulist))
            ulist.append(rich(x)); continue
        ulist = None
        if 'Mono' in font and color == CRIMSON and re.match(r'^[A-Z]?\d+(\.\d+)*\t', t):
            n, _, rest = t.partition('\t'); rest = re.sub(r'\s+', ' ', rest)
            # a numbered statement (a sentence) or a numbered subheading
            if len(rest) > 80 or (rest.endswith('.') and len(rest) > 50) or rest.endswith(':'):
                cur['b'].append(('clause', n, esc(us(rest))))
            else: cur['b'].append(('h3', n, esc(us(rest))))
            continue
        if 'SemiBold' in font: cur['b'].append(('h4', esc(us(t)))); continue
        if 'Italic' in font: cur['b'].append(('disc', rich(x))); continue
        if color == CRIMSON and size and size > 20: cur['b'].append(('close', esc(us(re.sub(r'\s+', ' ', t))))); continue
        cur['b'].append(('p', rich(x)))
    return dict(title=us(title), code=code, tag=eyebrow_tag, sections=sections, contents=contents, changed=sorted(set(CHANGED)))

def quote_html(ps):
    out = []
    for p in ps:
        s = ''
        for r in runs(p):
            col = str(r.font.color.rgb) if r.font.color is not None and r.font.color.type is not None else ''
            t = esc(us(r.text)).replace('\n', ' ')
            s += f'<span class="pol-qg">{t}</span>' if col and col not in ('FFFFFF',) else t
        out.append(re.sub(r'\s+', ' ', s).strip())
    return out

def render(doc, page_id, eyebrow):
    """the page body (HTML) and its plain text (Markdown)"""
    secs = doc['sections']
    def sid(s, i): return 'section-' + (s['n'].split('.')[0].lower() if s['n'] else re.sub(r'[^a-z0-9]+', '-', s['t'].lower()).strip('-'))
    h1 = doc['title']
    # the grey second line of the title, as on the cover (Ethical Framework: "Engagement & Collaboration")
    m = re.match(r'(Ethical Framework for Project) (Engagement & Collaboration)$', h1)
    h1h = (esc(m.group(1)) + ' <span class="ef-g">' + esc(m.group(2)) + '</span>') if m else esc(h1)
    tag = doc['tag'] or ''
    body = (f'<section class="ph ef-ph" data-tone="ink,ink"><p class="mono ef-eb">{esc(eyebrow)}</p>'
            f'<h1 class="dsp d-l">{h1h}</h1>' + (f'<p class="mono ef-tag">{esc(tag)}</p>' if tag else '') + '</section>\n')
    md = f'{eyebrow}\n\n# {h1}\n\n' + (f'{tag}\n\n' if tag else '')
    if doc['contents']:
        body += ('<nav class="pol pol-toc" data-tone="ink,ink" aria-label="Contents"><div><h2 class="hd">Contents</h2></div><ol class="pol-b">' +
                 ''.join(f'<li><a href="#{sid(s, i)}"><span class="mono">{esc(s["n"])}</span>{esc(s["t"])}</a></li>' for i, s in enumerate(secs)) + '</ol></nav>\n')
    for i, s in enumerate(secs):
        num = (s['n'] + ' ') if s['n'] else ''
        disp = (s['n'].split('.')[0] + '. ') if re.match(r'^\d', s['n']) else ((s['n'] + ' ') if s['n'] else '')
        b = ''; mdb = ''
        for blk in s['b']:
            k = blk[0]
            if k == 'p': b += f'<p>{blk[1]}</p>'; mdb += html.unescape(re.sub('<[^>]+>', '', blk[1])) + '\n\n'
            elif k == 'ul': b += '<ul>' + ''.join(f'<li>{x}</li>' for x in blk[1]) + '</ul>'; mdb += ''.join('- ' + html.unescape(x) + '\n' for x in blk[1]) + '\n'
            elif k == 'h3': b += f'<h3 class="ef-cl"><span class="mono">{blk[1]}</span>{blk[2]}</h3>'; mdb += f'### {blk[1]} {html.unescape(blk[2])}\n\n'
            elif k == 'clause': b += f'<p class="pol-cl"><span class="mono">{blk[1]}</span>{blk[2]}</p>'; mdb += f'{blk[1]} {html.unescape(blk[2])}\n\n'
            elif k == 'h4': b += f'<h3 class="pol-h4">{blk[1]}</h3>'; mdb += f'**{html.unescape(blk[1])}**\n\n'
            elif k == 'disc': b += f'<p class="ef-disc">{blk[1]}</p>'; mdb += html.unescape(blk[1]) + '\n\n'
            elif k == 'close': b += f'<p class="ef-close dsp">{blk[1]}</p>'; mdb += f'**{html.unescape(blk[1])}**\n\n'
            elif k == 'so': b += f'<p class="mono ef-so">{esc(blk[1])}</p>'; mdb += blk[1] + '\n\n'
            elif k == 'table': b += blk[1]; mdb += blk[2] + '\n'
            elif k == 'fill': b += '<table class="pol-fill"><tbody>' + ''.join(f'<tr><th scope="row">{esc(x)}</th><td></td></tr>' for x in blk[1]) + '</tbody></table>'; mdb += ''.join(f'- {x}:\n' for x in blk[1]) + '\n'
            elif k == 'end':
                l = blk[1]; b += '<div class="ef-end"><p class="dsp ef-nm">' + esc(l[0]) + '</p>' + ''.join(f'<p class="mono">{esc(x)}</p>' for x in l[1:]) + '</div>'; mdb += '\n'.join(l) + '\n\n'
            elif k == 'quoteH': b += '<blockquote class="pol-q dsp">' + blk[1] + '</blockquote>'; mdb += '> ' + html.unescape(re.sub('<[^>]+>', '', blk[1])) + '\n\n'
            elif k == 'quote':
                q = quote_html(blk[1]); b += '<blockquote class="pol-q dsp">' + ' '.join(q) + '</blockquote>'; mdb += '> ' + html.unescape(re.sub('<[^>]+>', '', ' '.join(q))) + '\n\n'
        body += f'<section class="pol" data-tone="ink,ink" id="{sid(s, i)}"><div><h2 class="hd">{esc(disp + s["t"])}</h2></div><div class="pol-b">{b}</div></section>\n'
        md += f'## {disp}{s["t"]}\n\n{mdb}'
    body += '<p class="ef-back"><a class="back" href="/resources/">← Resources</a></p>'
    md = re.sub(r'\n{3,}', '\n\n', md).strip() + '\n'
    return body, md

CSS = """
/* studio policy pages (16 December 2026): document index with links through the Resources sign-in, numbered statements, lists, pull quote, contents */
.pol-b .pol-cl{display:grid;grid-template-columns:3.2em 1fr;gap:0 10px}.pol-cl .mono{color:var(--crimson);font-size:12px;letter-spacing:.07em;padding-top:.3em}
.pol-b .pol-h4{font:600 16px/1.45 var(--body);margin:26px 0 0}
.pol-b ul{list-style:none;padding-left:0}.pol-b ul li{position:relative;padding-left:22px}.pol-b ul li::before{content:"";position:absolute;left:2px;top:.62em;width:7px;height:7px;background:var(--crimson)}
.pol-b .pol-q{font-size:clamp(28px,3vw,46px);line-height:.95;color:var(--crimson);text-transform:uppercase;margin:0 0 34px;max-width:16em}.pol-qg{color:var(--concrete)}
.pol-b td.mono{font:500 12px/1.45 var(--mono);letter-spacing:.06em;white-space:nowrap;color:var(--concrete)}
.pol-ix a.gw{text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:.18em;transition:color .2s}.pol-ix a.gw:hover,.pol-ix a.gw:focus-visible{color:var(--crimson)}
.pol-ix a.gw::after{content:" ↗";font-family:var(--mono);font-size:.8em;color:var(--crimson)}
.pol-this{display:inline-block;margin-left:8px;font-size:10.5px;letter-spacing:.07em;color:var(--crimson);text-transform:uppercase}
.pol-fill th{width:55%}
.pol-b th.pol-rh{font:600 14px/1.45 var(--body);letter-spacing:0;text-transform:none;color:var(--ink)}
.pol-toc ol{list-style:none;padding:0;columns:2;column-gap:40px}.pol-toc li{break-inside:avoid;margin:0 0 8px}.pol-toc a{text-decoration:none}.pol-toc a:hover{color:var(--crimson)}
.pol-toc .mono{display:inline-block;min-width:3.2em;color:var(--crimson);font-size:12px;letter-spacing:.07em}
@media(max-width:700px){.pol-toc ol{columns:1}.pol-b td.mono{white-space:normal}.pol-ix tr{display:block;padding:12px 0;border-bottom:1px solid var(--line)}.pol-ix td{display:block;border:0;padding:3px 0}.pol-ix thead{display:none}}
"""
