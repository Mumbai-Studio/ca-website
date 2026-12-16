"""The forms of a design delivery volume (CA – DD), taken out as a document of their own: the pages headed "FORM ...", with their
fillable fields, in the same order. The volume itself is not changed (16 December 2026)."""
import re
import pymupdf, pikepdf

def form_pages(path):
    doc = pymupdf.open(path); out = []
    for i, p in enumerate(doc):
        lines = [l.strip() for l in p.get_text().split('\n') if l.strip()][:6]
        if any(re.match(r'^FORM [A-Z0-9]{1,2} · CA', l) for l in lines): out.append(i)
    return out

def form_letters(path):
    doc = pymupdf.open(path); seen = []
    for i in form_pages(path):
        for l in doc[i].get_text().split('\n'):
            m = re.match(r'^FORM ([A-Z0-9]{1,2}) · CA', l.strip())
            if m and m.group(1) not in seen: seen.append(m.group(1)); break
    return seen

def extract(src, dst, title=''):
    keep = form_pages(src); ks = set(keep)
    pdf = pikepdf.open(src)
    for i in reversed(range(len(pdf.pages))):
        if i not in ks: del pdf.pages[i]
    kept = set()
    for pg in pdf.pages:
        an = pg.obj.get('/Annots')
        if an is None: continue
        na = pikepdf.Array()
        for a in an:
            if a.get('/Subtype') == '/Link':
                act = a.get('/A')
                if act is not None and act.get('/S') == '/URI': na.append(a)
                continue                       # links to other pages of the volume go: those pages are not here
            na.append(a); kept.add(a.objgen)
        pg.obj['/Annots'] = na
    af = pdf.Root.get('/AcroForm')
    if af is not None and '/Fields' in af:
        def live(f):
            kids = f.get('/Kids')
            if kids is not None:
                nk = pikepdf.Array([k for k in kids if live(k)])
                if len(nk) == 0: return f.objgen in kept
                f['/Kids'] = nk; return True
            return f.objgen in kept
        af['/Fields'] = pikepdf.Array([f for f in af['/Fields'] if live(f)])
    for k in ('/Outlines', '/Names', '/OpenAction', '/PageLabels', '/StructTreeRoot', '/Dests'):
        if k in pdf.Root: del pdf.Root[k]
    if '/PageMode' in pdf.Root: del pdf.Root['/PageMode']
    if title: pdf.docinfo['/Title'] = title
    pdf.remove_unreferenced_resources()
    pdf.save(dst, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
    return [i + 1 for i in keep]
