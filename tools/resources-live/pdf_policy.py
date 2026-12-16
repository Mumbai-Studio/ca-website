#!/usr/bin/env python3
"""A studio policy (CA – POL series, CA document standard) read from its issued PDF into the same sections and blocks that
policy_pages.build() reads from a Word file, so policy_pages.render() lays it out the same way. Used where the issued
document exists only as a PDF (VOL IIA final, 16 December 2026).

Reading rules (the CA document standard's layout, A4):
- running header (y < 60) and page number are left out; so are the cover, the quote page after it, the contents page and
  the back page ("Follow the studios").
- 33 pt heading: a new section; its title in sentence case from the contents page.
- crimson mono number at the left edge (1.1, 13.4): a numbered statement, or a numbered subheading when its line is semibold.
- table: a row of grey mono column headings; rows separated by a larger gap; first column semibold.
- a page with white text only: an inner quote page, kept as the pull quote of the next section."""
import re, html
import pymupdf
import policy_pages as PP

CRIMSON, INK, GREY, WHITE = 0xa7182c, 0x16161a, 0x66666c, 0xffffff

def lines_of(page):
    out = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = [s for s in l['spans'] if s['text'].strip()]
            if sp: out.append({'y': round(l['bbox'][1], 1), 'y1': l['bbox'][3], 'x': round(l['bbox'][0], 1), 'sp': sp})
    out.sort(key=lambda l: (l['y'], l['x']))
    # spans on the same baseline but in separate lines (table cells): keep apart, ordered by x
    return out

def is_mono(s): return 'Mono' in s['font']
def txt(l): return re.sub(r'\s+', ' ', ''.join(s['text'] for s in l['sp'])).strip()

def contents_map(doc):
    m = {}
    for p in doc:
        t = p.get_text()
        if 'CONTENTS' not in t[:400].upper(): continue
        for l in lines_of(p):
            if len(l['sp']) >= 1 and is_mono(l['sp'][0]) and l['sp'][0]['color'] == CRIMSON and re.fullmatch(r'[A-Z]?\d+(\.\d+)?', l['sp'][0]['text'].strip()):
                pass
        # rows: number (crimson mono) then title on the same y
        L = lines_of(p)
        for a in L:
            n = txt(a)
            if is_mono(a['sp'][0]) and a['sp'][0]['color'] == CRIMSON and re.fullmatch(r'[A-Z]?\d+(\.\d+)?', n):
                t2 = [b for b in L if abs(b['y'] - a['y']) < 3 and b['x'] > a['x'] + 10 and not is_mono(b['sp'][0])]
                if t2: m[n] = txt(min(t2, key=lambda b: b['x']))
        break
    return m

def build(path):
    doc = pymupdf.open(path); n = len(doc); _bul.clear(); _rules.clear(); PP.CHANGED.clear(); set_body_font(doc)
    cmap = contents_map(doc)
    title = code = tag = ''
    # cover: code (mono, top right), title (large white), tag line (mono white)
    cov = lines_of(doc[0])
    for l in cov:
        t = txt(l)
        m = re.search(r'CA – POL – VOL [IVX]+[AB]?', t)
        if m and not code: code = m.group(0)
    big = [l for l in cov if l['sp'][0]['size'] > 40]
    title = ' '.join(txt(l) for l in big)
    sections = []; cur = None; pending_quote = []
    for pno in range(n):
        p = doc[pno]; L = lines_of(p)
        if pno == 0 or pno == n - 1: continue
        if L and all(s['color'] in (WHITE, 0xdadad6) for l in L for s in l['sp']):      # a crimson quote page
            big = [l for l in L if l['sp'][0]['size'] > 30]
            if pno == 1 or 'OUR PROJECTS EVOLVE' in ' '.join(txt(l) for l in big).upper(): continue
            pending_quote = big; continue
        body = [l for l in L if l['y'] > 60 and not (is_mono(l['sp'][0]) and l['y'] > 770)]
        if any(txt(l) == 'CONTENTS' and l['sp'][0]['size'] > 30 for l in body): continue
        i = 0
        while i < len(body):
            l = body[i]; s0 = l['sp'][0]; t = txt(l)
            # eyebrow (SECTION 1.0 · ..., ANNEXURES, PREFACE)
            if is_mono(s0) and s0['size'] < 7.6 and s0['color'] == CRIMSON: i += 1; continue
            if s0['size'] > 30:                                   # section heading
                num = s0['text'].strip() if s0['color'] == CRIMSON and re.fullmatch(r'[A-Z]?\d+(\.\d+)?', s0['text'].strip()) else ''
                name = re.sub(r'\s+', ' ', ''.join(s['text'] for s in l['sp'][1:] if num) if num else t).strip()
                # a heading over two lines
                j = i + 1
                while j < len(body) and body[j]['sp'][0]['size'] > 30: name += ' ' + txt(body[j]); j += 1
                ttl = cmap.get(num) or (name[:1] + name[1:].lower())
                if not num and name.upper().startswith('PREFACE'): ttl = 'Preface'
                cur = {'n': num, 't': PP.us(ttl), 'b': []}; sections.append(cur)
                if pending_quote: cur['b'].append(('quoteL', pending_quote)); pending_quote = []
                i = j; continue
            if cur is None: i += 1; continue
            # a table: a row of grey mono headings over ruled rows (each row has a rule under it)
            heads = [b for b in body if abs(b['y'] - l['y']) < 1.5 and is_mono(b['sp'][0]) and b['sp'][0]['color'] == GREY and b['sp'][0]['size'] < 7.6]
            if is_mono(s0) and s0['color'] == GREY and s0['size'] < 7.6 and len(heads) >= 2:
                hd_y = max(h['y1'] for h in heads); x0 = min(h['x'] for h in heads) - 3
                ys = sorted({round(r.y0, 1) for r in rules(p) if r.y0 > hd_y - 1 and r.x1 > x0 + 20})
                stop = [b['y'] for b in body if b['y'] > hd_y and (b['x'] < x0 - 2 or b['sp'][0]['size'] > 30)]
                # the next table's heading row ends this one (with the subheading above it)
                g = [b for b in body if b['y'] > hd_y + 2 and is_mono(b['sp'][0]) and b['sp'][0]['color'] == GREY and b['sp'][0]['size'] < 7.6]
                stop += [b['y'] for b in g if sum(abs(c['y'] - b['y']) < 1.5 for c in g) >= 2]
                if stop: ys = [y for y in ys if y < min(stop)]
                # keep rules that follow one another closely; the first is the heading's own rule
                band = [ys[0]] if ys else []
                for y in ys[1:]:
                    if y - band[-1] > 150: break
                    band.append(y)
                cols = sorted(h['x'] for h in heads); hd = [txt(h) for h in sorted(heads, key=lambda h: h['x'])]
                rows = []
                for a, b in zip(band, band[1:]):
                    cells = [[] for _ in cols]
                    for c in body:
                        if a < c['y'] + 2 < b + 1 and c['x'] >= x0:
                            k = max(ci for ci, cx in enumerate(cols) if c['x'] >= cx - 4)
                            cells[k].append(txt(c))
                    rows.append([re.sub(r'(\w)- (\w)', r'\1-\2', re.sub(r'\s+', ' ', ' '.join(x))).strip() for x in cells])
                rows = [r for r in rows if any(r)]
                end = band[-1] if band else hd_y
                cur['b'].append(('tableL', hd, rows))
                i = next((k for k in range(i, len(body)) if body[k]['y'] > end - 1), len(body)); continue
            # a table to be filled in: labels (grey mono) one under another, nothing beside them
            if is_mono(s0) and s0['color'] == GREY and s0['size'] < 7.6:
                labs = []
                while i < len(body) and is_mono(body[i]['sp'][0]) and body[i]['sp'][0]['color'] == GREY and body[i]['sp'][0]['size'] < 7.6:
                    labs.append(txt(body[i])); i += 1
                cur['b'].append(('fill', [proper(x[:1] + x[1:].lower()) for x in labs])); continue
            # a numbered statement or subheading
            if is_mono(s0) and s0['color'] == CRIMSON and re.fullmatch(r'[A-Z]?\d+(\.\d+)+', t) and l['x'] < 60:
                nxt = [b for b in body[i + 1:i + 3] if abs(b['y'] - l['y']) < 4]
                if nxt:
                    b0 = nxt[0]; semi = b0['sp'][0]['font'] != body_font(body)
                    if semi and b0['sp'][0]['size'] > 9.5:
                        cur['b'].append(('h3', t, html.escape(PP.us(txt(b0)), quote=False))); i = body.index(b0) + 1; continue
                    para, j = gather(body, body.index(b0))
                    cur['b'].append(('clause', t, html.escape(PP.us(para), quote=False))); i = j; continue
                i += 1; continue
            # the principals' sign-off: a large name, then mono lines
            if s0['size'] > 15 and not is_mono(s0):
                lines = [t.title() if t.isupper() else t]; j = i + 1
                while j < len(body) and is_mono(body[j]['sp'][0]): lines.append(txt(body[j])); j += 1
                cur['b'].append(('end', lines)); i = j; continue
            if is_mono(s0) and s0['color'] == GREY: cur['b'].append(('so', PP.us(t))); i += 1; continue
            if s0['size'] < 8.8 and s0['color'] == GREY:          # the intellectual property notice
                para, j = gather(body, i); cur['b'].append(('disc', html.escape(PP.us(para), quote=False))); i = j; continue
            if s0['font'] != body_font(body) and s0['size'] > 9.5 and s0['color'] == INK and not is_mono(s0):   # a small semibold heading
                cur['b'].append(('h4', html.escape(PP.us(t), quote=False))); i += 1; continue
            if s0['color'] == CRIMSON and s0['size'] > 20:
                para, j = gather(body, i); cur['b'].append(('close', html.escape(PP.us(para), quote=False))); i = j; continue
            # list items: indented under a statement, marked by a square
            if l['x'] > 92 and has_bullet(p, l):
                items = []
                while i < len(body) and body[i]['x'] > 92 and has_bullet(p, body[i]):
                    para, j = gather(body, i, item=True, page=p); items.append(html.escape(PP.us(para), quote=False)); i = j
                cur['b'].append(('ul', items)); continue
            para, j = gather(body, i); cur['b'].append(('p', html.escape(PP.us(para), quote=False))); i = j
    return dict(title=PP.us(title.title() if title.isupper() else title), code=code, tag='', sections=sections, contents=bool(cmap), changed=sorted(set(PP.CHANGED)))

_bf = {}
def body_font(body):
    return _bf.get('doc', '')
def set_body_font(doc):
    from collections import Counter
    c = Counter(s['font'] for p in doc for l in lines_of(p) for s in l['sp'] if not is_mono(s) and abs(s['size'] - 9.8) < .3)
    _bf['doc'] = c.most_common(1)[0][0]
_rules = {}
def rules(page):
    if page.number not in _rules:
        _rules[page.number] = [d['rect'] for d in page.get_drawings() if d['rect'].height < 1.2 and d['rect'].width > 40]
    return _rules[page.number]

def has_bullet(page, l):
    key = (page.number, )
    if key not in _bul:
        sq = []
        for d in page.get_drawings():
            r = d['rect']
            if 2 < r.width < 8 and 2 < r.height < 8 and abs(r.width - r.height) < 1: sq.append(r)
        _bul[key] = sq
    return any(abs((r.y0 + r.y1) / 2 - (l['y'] + l['y1']) / 2) < 6 and r.x1 < l['x'] + 1 for r in _bul[key])
_bul = {}

def gather(body, i, item=False, page=None):
    """a paragraph: lines at the same left edge and size, close together"""
    l = body[i]; out = [txt(l)]; x = l['x']; sz = l['sp'][0]['size']; last = l['y']; j = i + 1
    while j < len(body):
        b = body[j]
        if abs(b['x'] - x) > 2 or abs(b['sp'][0]['size'] - sz) > .3 or b['y'] - last > 17.2 or is_mono(b['sp'][0]): break
        if item and has_bullet(page, b): break
        out.append(txt(b)); last = b['y']; j += 1
    s = ' '.join(out)
    s = re.sub(r'(\w)- (\w)', lambda m: m.group(1) + '-' + m.group(2), s)    # a hyphen at a line end stays a hyphen
    return re.sub(r'\s+', ' ', s).strip(), j
PROPER = ['Mumbai', 'Riyadh', 'India', 'Saudi Arabia', 'Collaborative Architecture']
def proper(t):
    for w in PROPER: t = re.sub(r'\b' + w + r'\b', w, t, flags=re.I)
    return t
def has_bullet_any(b):
    return any(abs((r.y0 + r.y1) / 2 - (b['y'] + b['y1']) / 2) < 6 and r.x1 < b['x'] + 1 for sq in _bul.values() for r in sq)

def to_blocks(d, only=None):
    """tables and quotes into the HTML blocks policy_pages.render() draws. only: when given, the volumes that are linked in the
    document index tables, each to its public page; the others are named without a link"""
    for s in d['sections']:
        nb = []
        for b in s['b']:
            if b[0] == 'tableL':
                hd, rows = b[1], b[2]
                cap = [re.sub(r'collaborative architecture', 'Collaborative Architecture', h[:1] + h[1:].lower(), flags=re.I) for h in hd]
                if cap[0].lower().startswith('volume'):
                    split = '/' in cap[0]                          # one column "Volume / document": volume · title in each cell
                    if split: cap = ['Volume', 'Document'] + cap[1:]
                    h = '<table class="pol-ix"><thead><tr>' + ''.join(f'<th scope="col">{html.escape(x)}</th>' for x in cap) + '</tr></thead><tbody>'
                    md = '| ' + ' | '.join(cap) + ' |\n|' + '---|' * len(cap) + '\n'
                    for r in rows:
                        if split:
                            vol, name = (r[0].split(' · ', 1) + [''])[:2]; rest = r[1:]
                        else:
                            vol = r[0]; name = r[1] if len(r) > 1 else ''; rest = r[2:]
                        this = 'THIS DOCUMENT' in name.upper() or vol == d.get('code')
                        name = re.sub(r'\s*THIS DOCUMENT\s*', ' ', name, flags=re.I).strip()
                        if this: doc = html.escape(name) + ' <span class="mono pol-this">This document</span>'
                        elif only is None: doc = PP.gate_link(vol, html.escape(name))
                        elif vol in only: doc = f'<a href="{only[vol]}" class="gw">{html.escape(name)}</a>'
                        else: doc = html.escape(name)
                        h += f'<tr><td class="mono">{html.escape(vol)}</td><td>{doc}</td>' + ''.join(f'<td>{html.escape(x)}</td>' for x in rest) + '</tr>'
                        if this: mdn = name + ' (this document)'
                        elif only is None: mdn = name + f' ([restricted, by passkey](https://collaborativearchitecture.com{PP.GATE}{PP.VOL.get(vol, "")}))'
                        elif vol in only: mdn = f'[{name}](https://collaborativearchitecture.com{only[vol]})'
                        else: mdn = name
                        md += '| ' + ' | '.join([vol, mdn] + rest) + ' |\n'
                    nb.append(('table', h + '</tbody></table>', md)); continue
                h = '<table><thead><tr>' + ''.join(f'<th scope="col">{html.escape(x)}</th>' for x in cap) + '</tr></thead><tbody>'
                md = '| ' + ' | '.join(cap) + ' |\n|' + '---|' * len(cap) + '\n'
                for r in rows:
                    r = [PP.us(x) for x in r]
                    h += '<tr>' + ''.join((f'<th scope="row" class="pol-rh">{html.escape(v)}</th>' if k == 0 else f'<td data-l="{html.escape(cap[k])}">{html.escape(v)}</td>') for k, v in enumerate(r)) + '</tr>'
                    md += '| ' + ' | '.join(r) + ' |\n'
                nb.append(('table', h + '</tbody></table>', md)); continue
            if b[0] == 'quoteL':
                q = ''
                for l in b[1]:
                    for sp in l['sp']:
                        t = html.escape(PP.us(sp['text']), quote=False)
                        q += f'<span class="pol-qg">{t}</span>' if sp['color'] != WHITE else t
                    q += ' '
                q = re.sub(r'\s+', ' ', q).strip()
                # the quote is set in capitals on its page: written in sentence case here (the page shows it in capitals)
                q = re.sub(r'(^|[.!?“]\s*(?:</?span[^>]*>\s*)*)([a-z])', lambda m: m.group(1) + m.group(2).upper(), re.sub(r'>([^<]*)<', lambda m: '>' + m.group(1).lower() + '<', '>' + q + '<')[1:-1])
                nb.append(('quoteH', re.sub(r'“\s+', '“', q))); continue
            nb.append(b)
        mg = []
        for b in nb:
            if mg and b[0] == 'table' and mg[-1][0] == 'table' and mg[-1][1].split('<tbody>')[0] == b[1].split('<tbody>')[0]:
                mg[-1] = ('table', mg[-1][1].replace('</tbody></table>', '') + b[1].split('<tbody>', 1)[1], mg[-1][2] + b[2].split('\n', 2)[2]); continue
            mg.append(b)
        s['b'] = mg
    return d


def public(d, drop=()):
    """the public web page of a policy leaves out its forms (fill-in fields, and the annexures and sign-off that are forms);
    the PDF in Resources keeps them (review of 17 December 2026)"""
    keep = []
    for sec in d['sections']:
        if any(sec['t'].lower().startswith(x.lower()) or sec['n'] == x for x in drop): continue
        bl = [b for b in sec['b'] if b[0] != 'fill']
        # "Related studio documents" repeats the document index at the start: only the index stays (17 December 2026)
        out = []; skip = False
        for b in bl:
            if b[0] == 'h4' and str(b[1]).strip().lower().startswith('related studio documents'): skip = True; continue
            if skip and b[0] == 'table': skip = False; continue
            skip = False; out.append(b)
        sec['b'] = out
        if out: keep.append(sec)
    d['sections'] = keep
    return d
