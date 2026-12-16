#!/usr/bin/env python3
"""Patch 2026-12-16-project1: Project Resources, the Sustainability Framework page and footer link, the new Ethical Framework.

On top of 2026-12-10-combined1 (live). Usage: project1.py <live copy: upload/ and private/> <source PDFs and Word files> <out>

- Resources: a new restricted area, Project Resources, with four parts (Client, Consultant, Contracting Agency, Supplier /
  Vendor). Each part opens only with an access code issued for that part (a Client or Consultant Resources code does not open
  it). Lists in three groups: Design Delivery, Policy Statements, Forms.
- Documents: the four design delivery volumes (CA – DD – VOL I, II, III, IIIA), the studio policies CA – POL – VOL I (new
  Ethical Framework), VOL IIA and IIB (Sustainability Framework and its forms), VOL IIIA and IIIB (Supplier Code of Conduct and
  its forms). Web view without cover, quote page and back page; these stay in the PDF downloads.
- Footer of every page: "Sustainability framework" below "Ethical framework", opening /resources/sustainability-framework/.
- /resources/ethical-framework/: the new text; the header gets its white bar when it comes back on scrolling up (it had none).
- The Related document index links to the documents through the sign-in only (#doc-<id>), on the pages, in the web view and
  in each studio policy PDF."""
import sys, os, re, json, shutil, hashlib, subprocess, glob, html
import pymupdf
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import policy_pages as PP
import forms_extract as FX
LIVE, SRC, OUT = sys.argv[1:4]
SRC2 = sys.argv[4] if len(sys.argv) > 4 else SRC          # the issued studio policies (final, 16 December 2026)
import pdf_policy as PDFP
def source(k):
    f = os.path.join(SRC2, k + '-src.pdf')
    return f if k in ('sfs', 'sff', 'scc', 'rpf') and os.path.isfile(f) else os.path.join(SRC, k + '-src.pdf')
VERSION = os.environ.get('VERSION', '2026-12-17-project2'); TODAY = '2026-12-17'
ORIGIN = 'https://collaborativearchitecture.com'
rd = lambda p: open(p, encoding='utf-8').read()
def wr(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8', newline='\n').write(t)
h12 = lambda b: hashlib.sha256(b if isinstance(b, bytes) else b.encode('utf-8')).hexdigest()[:12]
def sub(t, a, b, n=1, what=''):
    c = t.count(a)
    if c != n: raise SystemExit(f'{what}: expected {n} of {a[:90]!r}, found {c}')
    return t.replace(a, b)
L = os.path.join(LIVE, 'upload'); LP = os.path.join(LIVE, 'private', '_private', 'resources', 'docs')
UP = os.path.join(OUT, 'upload'); PV = os.path.join(OUT, 'private', '_private', 'resources', 'docs')
for d in (UP, os.path.join(OUT, 'private')): shutil.rmtree(d, ignore_errors=True)
os.makedirs(UP); os.makedirs(PV)
changed = set()
def put(rel, text): wr(os.path.join(UP, rel), text); changed.add(rel)

# ------------------------------------------------------------------ documents of the sign-in (private folder)
P4 = ['pclient', 'pcons', 'pcontr', 'psupp']
DOCS = {
 'ethics':         dict(k='ef',   code='CA – POL – VOL I',   title='Ethical Framework for Project Engagement & Collaboration', name='CA-POL-VOL-I-Ethical-Framework.pdf', areas=['client', 'aor', 'cons'] + P4),
 'dd-revision':    dict(k='ddr',  code='CA – DD – VOL I',    title='Design Revision & Specification Register', name='CA-DD-VOL-I-Design-Revision-and-Specification-Register.pdf', areas=['pclient', 'pcons']),
 'dd-samples-a':   dict(k='ddsa', code='CA – DD – VOL IIIA', title='ID Sample, Prototype, Mock-up Submission (Abridged)', name='CA-DD-VOL-IIIA-ID-Sample-Prototype-Mock-up-Submission-Abridged.pdf', areas=P4),
 'dd-samples-d':   dict(k='dds',  code='CA – DD – VOL III',  title='ID Sample, Prototype, Mock-up Submission (Expanded)', name='CA-DD-VOL-III-ID-Sample-Prototype-Mock-up-Submission-Expanded.pdf', areas=P4),
 'dd-variation':   dict(k='ddv',  code='CA – DD – VOL II',   title='Construction Phase Variation & Specification Control', name='CA-DD-VOL-II-Construction-Phase-Variation-and-Specification-Control.pdf', areas=['pclient', 'pcons', 'pcontr']),
 # the forms of each design delivery volume, as documents of their own (the volumes keep them too): 16 December 2026, review 11w
 'dd-revision-forms':  dict(k='ddr',  forms=1, code='CA – DD – VOL I',    title='Design Revision & Specification Register: Forms', name='CA-DD-VOL-I-Design-Revision-and-Specification-Register-Forms.pdf', areas=['pclient', 'pcons']),
 'dd-samples-a-forms': dict(k='ddsa', forms=1, code='CA – DD – VOL IIIA', title='ID Sample, Prototype, Mock-up Submission (Abridged): Forms', name='CA-DD-VOL-IIIA-ID-Sample-Prototype-Mock-up-Submission-Abridged-Forms.pdf', areas=P4),
 'dd-samples-d-forms': dict(k='dds',  forms=1, code='CA – DD – VOL III',  title='ID Sample, Prototype, Mock-up Submission (Expanded): Forms', name='CA-DD-VOL-III-ID-Sample-Prototype-Mock-up-Submission-Expanded-Forms.pdf', areas=P4),
 'dd-variation-forms': dict(k='ddv',  forms=1, code='CA – DD – VOL II',   title='Construction Phase Variation & Specification Control: Forms', name='CA-DD-VOL-II-Construction-Phase-Variation-and-Specification-Control-Forms.pdf', areas=['pclient', 'pcons', 'pcontr']),
 'sustain':        dict(k='sfs',  code='CA – POL – VOL IIA', title='Sustainability Framework Statement', name='CA-POL-VOL-IIA-Sustainability-Framework-Statement.pdf', areas=P4),
 'supplier':       dict(k='scc',  code='CA – POL – VOL IIIA', title='Supplier Code of Conduct / Responsible Procurement Policy', name='CA-POL-VOL-IIIA-Supplier-Code-of-Conduct-and-Responsible-Procurement-Policy.pdf', areas=P4),
 'sustain-forms':  dict(k='sff',  code='CA – POL – VOL IIB', title='Sustainability Framework: Project Forms', name='CA-POL-VOL-IIB-Sustainability-Framework-Project-Forms.pdf', areas=P4),
 'supplier-forms': dict(k='rpf',  code='CA – POL – VOL IIIB', title='Responsible Procurement Forms', name='CA-POL-VOL-IIIB-Responsible-Procurement-Forms.pdf', areas=P4),
}
VOLID = {'CA – POL – VOL I': 'ethics', 'CA – POL – VOL IIA': 'sustain', 'CA – POL – VOL IIB': 'sustain-forms', 'CA – POL – VOL IIIA': 'supplier', 'CA – POL – VOL IIIB': 'supplier-forms'}
SCRUB = (glob.glob('/root/.claude/skills/synced/*/ca-document-scrub/scripts/ca_scrub.py') + glob.glob('/mnt/skills/user/ca-document-scrub/scripts/ca_scrub.py'))[0]
man = json.load(open(os.path.join(LP, 'manifest.json'), encoding='utf-8'))
for keep in ('capability', 'enquiry', 'aor', 'consultants'):      # unchanged: copied as they are
    shutil.copytree(os.path.join(LP, keep), os.path.join(PV, keep))
new_man = {k: man[k] for k in ('capability', 'enquiry')}
work = os.path.join(OUT, 'work'); shutil.rmtree(work, ignore_errors=True); os.makedirs(work)

def index_links(doc, own=''):
    """the document index tables of a studio policy (Related document index, Document index, Related studio documents): each
    listed volume other than the document itself, as a link over its row's document name: [page, x0, y0, x1, y1, id, name]
    in PDF points. Columns come from the table's own heading row (VOLUME, DOCUMENT, RELEVANCE; or VOLUME / DOCUMENT, RELEVANCE,
    where each cell reads "CA – POL – VOL I · Ethical Framework")."""
    out = []
    for pno, p in enumerate(doc):
        ws = p.get_text('words'); right = p.rect.width - 40
        for hv in [w for w in ws if w[4] == 'VOLUME']:
            row = [w for w in ws if abs(w[1] - hv[1]) < 3]
            hdoc = [w for w in row if w[4] == 'DOCUMENT' and w[0] > hv[0]]
            if not hdoc: continue
            split = hdoc[0][0] - hv[2] < 30                     # "VOLUME / DOCUMENT" in one column
            rel = [w for w in row if w[4] == 'RELEVANCE']
            xr = rel[0][0] if rel else right; xd = None if split else hdoc[0][0]; ytop = hv[3]
            vols = sorted([w for w in ws if w[4] == 'VOL' and w[1] > ytop and w[0] < (xr if split else xd)
                           and any(x[4] == 'POL' and abs(x[1] - w[1]) < 3 and x[0] < w[0] for x in ws)], key=lambda w: w[1])
            rows = []
            for v in vols:
                if rows and v[1] - rows[-1][1] > 60: break
                rows.append(v)
            for k, v in enumerate(rows):
                tok = [w for w in ws if abs(w[1] - v[1]) < 3 and v[2] < w[0] < v[2] + 30]
                if not tok: continue
                vol = 'CA – POL – VOL ' + tok[0][4]; id = VOLID.get(vol)
                y1 = rows[k + 1][1] - 4 if k + 1 < len(rows) else v[3] + 26
                if split:
                    dot = [w for w in ws if abs(w[1] - v[1]) < 3 and w[4] == '·' and w[0] < xr]
                    if not dot: continue
                    name = [w for w in ws if (abs(w[1] - v[1]) < 3 and dot[0][2] < w[0] < xr - 2) or (v[1] + 6 < w[1] < y1 and w[0] < xr - 2)]
                else:
                    name = [w for w in ws if xd - 2 <= w[0] < xr - 2 and v[1] - 4 <= w[1] < y1]
                label = ' '.join(w[4] for w in sorted(name, key=lambda w: (round(w[1]), w[0])))
                if not id or not name or 'THIS DOCUMENT' in label.upper() or vol == own: continue
                out.append([pno + 1, min(w[0] for w in name) - 2, min(w[1] for w in name) - 2, max(w[2] for w in name) + 2, max(w[3] for w in name) + 2, id, label])
    return out

def keep_links(id, links):
    """the Sustainability Framework (VOL IIA) links only to the Ethical Framework; its other related documents are named
    without a link (review 11w, 16 December 2026)"""
    return [l for l in links if l[5] == 'ethics'] if id == 'sustain' else links

for id, d in DOCS.items():
    o = os.path.join(PV, id); os.makedirs(o)
    src = source(d['k']); pre = os.path.join(work, id + '.pdf'); shutil.copyfile(src, pre)
    links = []
    if d.get('forms'): d['from'] = FX.extract(src, pre, d['title']); d['letters'] = FX.form_letters(src)
    if d['code'] in VOLID:      # the document index tables: links into the sign-in, in the PDF itself (16 December 2026)
        dd = pymupdf.open(pre); links = keep_links(id, index_links(dd, d['code']))
        for l in links:
            uri = f'{ORIGIN}/resources/ethical-framework/' if l[5] == 'ethics' and id == 'sustain' else f'{ORIGIN}/resources/access/#doc-{l[5]}'
            dd[l[0] - 1].insert_link({'kind': pymupdf.LINK_URI, 'from': pymupdf.Rect(l[1:5]), 'uri': uri})
        dd.save(pre + '.l.pdf', garbage=3, deflate=True); dd.close(); os.replace(pre + '.l.pdf', pre)
    pdf = os.path.join(o, 'file.pdf')
    r = subprocess.run(['python3', SCRUB, pre, pdf], capture_output=True, text=True)
    assert os.path.isfile(pdf), r.stdout[-600:] + r.stderr[-600:]
    rep = r.stdout
    doc = pymupdf.open(pdf); n = len(doc)
    raw = b''.join(doc.xref_object(x, compressed=True).encode('latin-1', 'replace') for x in range(1, doc.xref_length()))
    assert not doc.is_encrypted and doc.embfile_count() == 0, id
    for bad in (b'/JavaScript', b'/JS ', b'/Launch', b'/EmbeddedFile', b'/RichMedia', b'/XFA', b'/OpenAction', b'/AA '): assert bad not in raw, (id, bad)
    texts = [p.get_text() for p in doc]
    quote = [i + 1 for i, t in enumerate(texts[:3]) if 'OURPROJECTSEVOLVE' in re.sub(r'\s', '', t).upper()]
    if d.get('forms'): skip = []             # forms only: every sheet is shown
    else:
        assert 'FOLLOW THE STUDIOS' in texts[-1].upper(), id
        skip = sorted(set([1, n] + quote))      # web format: no cover, no quote page, no back page (16 December 2026)
    for i, p in enumerate(doc):
        if i + 1 in skip: continue
        pm = p.get_pixmap(dpi=110); Image.frombytes('RGB', (pm.width, pm.height), pm.samples).save(os.path.join(o, f'p-{i+1:02d}.jpg'), quality=82, dpi=(110, 110))
    size = os.path.getsize(pdf); assert size < 20 * 1024 * 1024, (id, size)
    # link rectangles on the sheets, in % of the page (the viewer draws them over the picture)
    W, H = doc[0].rect.width, doc[0].rect.height
    lk = {}
    for l in keep_links(id, index_links(doc, d['code'])) if d['code'] in VOLID else []:
        lk.setdefault(str(l[0]), []).append([round(l[1] / W * 100, 2), round(l[2] / H * 100, 2), round((l[3] - l[1]) / W * 100, 2), round((l[4] - l[2]) / H * 100, 2), l[5], l[6]])
    new_man[id] = {'title': d['title'], 'code': d['code'], 'areas': d['areas'], 'pages': n, 'skip': skip, 'file': 'file.pdf', 'name': d['name'], 'type': 'application/pdf', 'size': size,
                   'sha256': hashlib.sha256(open(pdf, 'rb').read()).hexdigest()}
    if lk: new_man[id]['links'] = lk
    if d.get('forms'): new_man[id]['from'] = d['from']; new_man[id]['forms'] = d['letters']
    print(f"{id:15s} {n:3d} pages, web view leaves out {skip}  {size/1e6:4.1f} MB  fields {sum(len(list(p.widgets())) for p in doc):4d}  links {sum(len(v) for v in lk.values())}  {rep.strip().splitlines()[-1] if rep.strip() else ''}")
for keep in ('aor', 'consultants'): new_man[keep] = man[keep]
json.dump(new_man, open(os.path.join(PV, 'manifest.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for f in ('.htaccess', 'index.html'): shutil.copyfile(os.path.join(LIVE, 'private', '_private', 'resources', f), os.path.join(OUT, 'private', '_private', 'resources', f))

# ------------------------------------------------------------------ assets: stylesheets and the sign-in script, under new names
def asset(old, extra, kind):
    t = rd(os.path.join(L, 'assets', old)) + extra
    name = f'{kind}.{h12(t)}.' + old.rsplit('.', 1)[1]; put('assets/' + name, t); return name
CSS_OLD, ACSS_OLD, AJS_OLD = 'resources.c06bb745a762.css', 'resources-access.bcde71ade1e5.css', 'resources-access.50de9167aea6.js'
PUBCSS = '''
/* Resources page: the public documents under Collaborative Methods (17 December 2026) */
.doors.pubs{gap:4px}
.doors.pubs>:first-child{margin-bottom:8px}
.doors.pubs>:not(:first-child){font-size:clamp(20px,1.75vw,30px);line-height:1;padding:3px 0;width:auto;max-width:100%}
.doors.pubs .tbs-d{font-family:var(--display);font-stretch:62%;font-weight:800;text-transform:uppercase;opacity:.55}
'''
CSS = asset(CSS_OLD, PP.CSS + PUBCSS, 'resources')
ACSS = asset(ACSS_OLD, rd(os.path.join(here, 'project1.css')), 'resources-access')
js = rd(os.path.join(here, 'access.src.js')); AJS = f'resources-access.{h12(js)}.js'; put('assets/' + AJS, js)
put('api/resources.php', rd(os.path.join(here, 'server', 'resources.php')))

# ------------------------------------------------------------------ the footer line, on every page that has the Ethical framework link
EFLI = '<li><a href="/resources/ethical-framework/" target="_self">Ethical framework</a></li>'
SFLI = '<li><a href="/resources/sustainability-framework/" target="_self">Sustainability framework</a></li>'
pages = {}
for f in sorted(glob.glob(os.path.join(L, '**', '*.html'), recursive=True)):
    rel = os.path.relpath(f, L); t = rd(f)
    if EFLI in t: pages[rel] = sub(t, EFLI, EFLI + SFLI, 1, rel)

# ------------------------------------------------------------------ the two policy pages
def policy_page(base, slug, d, eyebrow, title, desc, crumb):
    body, md = PP.render(d, slug, eyebrow)
    t = base; url = f'{ORIGIN}/resources/{slug}/'
    t = re.sub(r'<title>.*?</title>', f'<title>{html.escape(title)} | Collaborative Architecture</title>', t, count=1)
    t = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + html.escape(desc), t, count=1)
    t = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + html.escape(desc), t, count=1)
    t = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + html.escape(title) + ' | Collaborative Architecture', t, count=1)
    t = t.replace(f'{ORIGIN}/resources/ethical-framework/', url).replace('/resources/ethical-framework/index.md', f'/resources/{slug}/index.md')
    ld = re.search(r'<script type="application/ld\+json">(.*?)</script>', t, re.S).group(1); j = json.loads(ld)
    for g in j['@graph']:
        if g['@type'] == 'WebPage': g['name'] = f'{title} | Collaborative Architecture'; g['description'] = desc; g['dateModified'] = TODAY
        if g['@type'] == 'BreadcrumbList': g['itemListElement'][2]['name'] = crumb
    t = t.replace(ld, json.dumps(j, ensure_ascii=False, separators=(',', ':')))
    t = re.sub(r'<main id="main">.*?</main>', lambda m: '<main id="main">' + body + '</main>', t, count=1, flags=re.S)
    # restore the footer's own Ethical framework link, which the address swap above changed on the new page
    t = t.replace(f'<li><a href="/resources/{slug}/" target="_self">Ethical framework</a></li>', EFLI) if slug != 'ethical-framework' else t
    return t, md, d
EFBASE = pages['resources/ethical-framework/index.html']
ef_html, ef_md, efd = policy_page(EFBASE, 'ethical-framework', PP.build(os.path.join(SRC, 'ef.docx'), 'ethical-framework'), 'Resources · Studio Policy · CA – POL – VOL I', 'Ethical Framework',
    'The Ethical Framework of Collaborative Architecture: the principles that guide how the studio accepts projects, works with its partners and delivers its work.', 'Ethical Framework')
sf_html, sf_md, sfd = policy_page(EFBASE, 'sustainability-framework', PDFP.public(PDFP.to_blocks(PDFP.build(source('sfs')), only={'CA – POL – VOL I': '/resources/ethical-framework/'})), 'Resources · Studio Policy · CA – POL – VOL IIA', 'Sustainability Framework',
    'The Sustainability Framework Statement of Collaborative Architecture: the studio’s position, principles and commitments on sustainability, from design longevity and the extended design cycle to vernacular intelligence, craft, and place and people.', 'Sustainability Framework')
# the Supplier Code of Conduct as a public page (17 December 2026): without its forms (17.0 fields, Annexure A2 schedule, sign-off);
# its index links only to the public pages (Ethical Framework, Sustainability Framework)
scd = PDFP.public(PDFP.to_blocks(PDFP.build(source('scc')), only={'CA – POL – VOL I': '/resources/ethical-framework/', 'CA – POL – VOL IIA': '/resources/sustainability-framework/'}),
                  drop=('A2', 'Acknowledgement'))
scd['title'] = 'Supplier Code of Conduct and Responsible Procurement Policy'
sc_html, sc_md, scd = policy_page(EFBASE, 'supplier-code-of-conduct', scd, 'Resources · Studio Policy · CA – POL – VOL IIIA', 'Supplier Code of Conduct and Responsible Procurement Policy',
    'The Supplier Code of Conduct and Responsible Procurement Policy of Collaborative Architecture: what the studio expects of its suppliers, contractors and vendors on integrity, human rights, labor, safety, environment, materials and quality, and how concerns are raised and remedied.', 'Supplier Code of Conduct')
pages['resources/ethical-framework/index.html'] = ef_html; pages['resources/sustainability-framework/index.html'] = sf_html; pages['resources/supplier-code-of-conduct/index.html'] = sc_html
put('resources/ethical-framework/index.md', ef_md); put('resources/sustainability-framework/index.md', sf_md); put('resources/supplier-code-of-conduct/index.md', sc_md)
print('US spelling on the pages:', efd['changed'], sfd['changed'], scd['changed'])

# ------------------------------------------------------------------ Resources page: Project Resources between Consultant and Studio Resources
R = 'resources/index.html'
# public documents under Collaborative Methods (17 December 2026); Mapping Preview: title only until its document comes
pages[R] = sub(pages[R], '<nav class="doors" aria-label="Public"><a href="/resources/collaborative-methods/">Collaborative Methods</a></nav>',
               '<nav class="doors pubs" aria-label="Public"><a href="/resources/collaborative-methods/">Collaborative Methods</a><span class="tbs-d">Mapping Preview</span>'
               '<a href="/resources/sustainability-framework/">Sustainability Framework</a><a href="/resources/supplier-code-of-conduct/">Supplier Code of Conduct and <br>Responsible Procurement Policy</a></nav>', 1, R)
pages[R] = sub(pages[R], '<a href="/resources/access/#consultant" rel="nofollow">Consultant Resources</a>',
               '<a href="/resources/access/#consultant" rel="nofollow">Consultant Resources</a><a href="/resources/access/#project" rel="nofollow">Project Resources</a>', 1, R)
# every Resources page names the new stylesheet; the sign-in page the new stylesheet and script
for rel in list(pages):
    if rel.startswith('resources/'):
        pages[rel] = pages[rel].replace(CSS_OLD, CSS).replace(ACSS_OLD, ACSS).replace(AJS_OLD, AJS)
for rel, t in pages.items(): put(rel, t)

# ------------------------------------------------------------------ search engines and AI assistants
sm = rd(os.path.join(L, 'sitemap.xml'))
efu = f'<url><loc>{ORIGIN}/resources/ethical-framework/</loc><lastmod>2026-12-06</lastmod><priority>0.5</priority></url>'
sm = sub(sm, efu, efu.replace('2026-12-06', TODAY) + efu.replace('ethical-framework', 'sustainability-framework').replace('2026-12-06', TODAY) + efu.replace('ethical-framework', 'supplier-code-of-conduct').replace('2026-12-06', TODAY), 1, 'sitemap')
put('sitemap.xml', sm)
lt = rd(os.path.join(L, 'llms.txt'))
a = 'the client, consultant and studio documents are open by authorization only'
lt = sub(lt, a, 'the client, consultant, project and studio documents are open by authorization only', 1, 'llms resources')
efl = [l for l in lt.split('\n') if l.startswith('- [Ethical Framework]')][0]
lt = sub(lt, efl, efl + '\n- [Supplier Code of Conduct and Responsible Procurement Policy](https://collaborativearchitecture.com/resources/supplier-code-of-conduct/): what the studio expects of its suppliers, contractors and vendors, from business integrity, human rights and labor standards to health and safety, environment, responsible sourcing and quality; plain text at https://collaborativearchitecture.com/resources/supplier-code-of-conduct/index.md' + '\n- [Sustainability Framework](https://collaborativearchitecture.com/resources/sustainability-framework/): the studio policy on sustainability: design longevity, the extended design cycle, integrity over appearance, climate and resources, vernacular intelligence, craft and livelihoods, and place and people; plain text at https://collaborativearchitecture.com/resources/sustainability-framework/index.md', 1, 'llms ef')
put('llms.txt', lt)
lf = rd(os.path.join(L, 'llms-full.txt'))
i = lf.index(f'<!-- {ORIGIN}/resources/ethical-framework/ -->'); j = lf.index('<!-- ', i + 10)
blk = lambda slug, md: f'<!-- {ORIGIN}/resources/{slug}/ -->\n\n{md}\n---\n\nPage: {ORIGIN}/resources/{slug}/\nCollaborative Architecture, Mumbai and Riyadh: {ORIGIN}/\n\n---\n\n'
lf = lf[:i] + blk('ethical-framework', ef_md) + blk('sustainability-framework', sf_md) + blk('supplier-code-of-conduct', sc_md) + lf[j:]
put('llms-full.txt', lf)

# ------------------------------------------------------------------ version
put('version.txt', f'Collaborative Architecture website\nversion {VERSION}\npatch on top of 2026-12-10-combined1 (Project Resources: Client, Consultant, Contracting Agency and Supplier / Vendor, each with its own access code; the Sustainability Framework page and its footer link; the new Ethical Framework; the header bar on the Ethical Framework page; the forms of each design delivery volume as documents of their own; the Sustainability Framework links only to the Ethical Framework)\n')
json.dump({'css': CSS, 'acss': ACSS, 'ajs': AJS, 'old': [CSS_OLD, ACSS_OLD, AJS_OLD], 'changed': sorted(changed)}, open(os.path.join(OUT, 'build.json'), 'w'), indent=1)
print(len(changed), 'public files;', CSS, ACSS, AJS)
