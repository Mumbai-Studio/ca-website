#!/usr/bin/env python3
"""The documents of the restricted areas, for the private folder: cleaned PDFs, sheet pictures for the web view, manifest with
fingerprints. Usage: docs.py <folder with *-src.pdf> <draft docs folder (sheet pictures)> <out private dir>"""
import sys, os, json, shutil, hashlib, subprocess, glob
import pymupdf
from PIL import Image
src, pics, out = sys.argv[1:4]
SCRUB = glob.glob('/root/.claude/skills/synced/*/ca-document-scrub/scripts/ca_scrub.py')[0]
DOCS = {
 'capability': dict(k='cap',  areas=['client'], title='Capability Statement', name='Collaborative-Architecture-Capability-Statement-2027.pdf'),   # 2027 edition (8 December 2026)
 'enquiry':    dict(k='pef',  areas=['client'], title='Project Enquiry Form', name='CA-CR-VOL-I-Project-Enquiry-Form.pdf', render=True),
 'ethics':     dict(k='ef',   areas=['client', 'aor', 'cons'], title='Ethical Framework for Project Engagement & Collaboration', name='CA-ETHICS-Ethical-Framework.pdf'),
 'aor':        dict(k='aor',  areas=['aor'], title='Architects on Record Engagement Framework', name='CA-COLLAB-VOL-I-Architect-on-Record-Engagement-Framework.pdf'),
 'consultants':dict(k='cons', areas=['cons'], title='Consultants’ Engagement Framework', name='CA-COLLAB-VOL-II-Consultants-Engagement-Framework.pdf'),
}
dd = os.path.join(out, 'docs'); shutil.rmtree(dd, ignore_errors=True); man = {}
for id, d in DOCS.items():
    o = os.path.join(dd, id); os.makedirs(o)
    pdf = os.path.join(o, 'file.pdf')
    r = subprocess.run(['python3', SCRUB, os.path.join(src, d['k'] + '-src.pdf'), pdf], capture_output=True, text=True)
    assert os.path.isfile(pdf), r.stdout[-400:]
    doc = pymupdf.open(pdf); n = len(doc)
    # no active content: no script, no embedded file, no launch action, not encrypted
    cat = doc.pdf_catalog(); raw = b''.join(doc.xref_object(x, compressed=True).encode('latin-1', 'replace') for x in range(1, doc.xref_length()))
    assert not doc.is_encrypted and doc.embfile_count() == 0, id
    for bad in (b'/JavaScript', b'/JS ', b'/Launch', b'/EmbeddedFile', b'/RichMedia', b'/XFA', b'/OpenAction', b'/AA '): assert bad not in raw, (id, bad)
    if d.get('render'):
        for i, p in enumerate(doc):
            pm = p.get_pixmap(dpi=110); Image.frombytes('RGB', (pm.width, pm.height), pm.samples).save(os.path.join(o, f'p-{i+1:02d}.jpg'), quality=82, dpi=(110, 110))
    else:
        have = sorted(glob.glob(os.path.join(pics, d['k'], 'p-*.jpg')))
        assert len(have) == n, (id, len(have), n)   # one sheet per page (the capability statement's quote page, page 8, is drawn from its PDF)
        for f in have: shutil.copyfile(f, os.path.join(o, os.path.basename(f)))
    # web views: every document but the capability statement leaves out its quote page (2); the Ethical Framework also leaves out its red last page,
    # its view ending with the site footer (8 December 2026). Both stay in the PDFs. The viewer skips the same sheets.
    if id != 'capability': os.remove(os.path.join(o, 'p-02.jpg'))
    if id == 'ethics': os.remove(os.path.join(o, f'p-{n:02d}.jpg'))
    sheets = n
    size = os.path.getsize(pdf); assert size < 20 * 1024 * 1024, (id, size)
    man[id] = {'title': d['title'], 'areas': d['areas'], 'pages': sheets, 'file': 'file.pdf', 'name': d['name'], 'type': 'application/pdf', 'size': size, 'sha256': hashlib.sha256(open(pdf, 'rb').read()).hexdigest()}
    print(f"{id:12s} {n:3d} sheets  {size/1e6:5.1f} MB  fields {sum(len(list(p.widgets())) for p in doc):4d}  {d['name']}")
json.dump(man, open(os.path.join(dd, 'manifest.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(os.path.join(out, '.htaccess'), 'w').write('Require all denied\nDeny from all\n'); open(os.path.join(out, 'index.html'), 'w').write('')
print('total', sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(out) for f in fs) // 1024 // 1024, 'MB')
