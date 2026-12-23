#!/usr/bin/env python3
"""Packs live patch 2026-12-23-hover1 (built by make_patch_hover1.py) into the zip for the host.
Usage: pack_hover1.py <full site of sectors2> <build out dir> <zip folder>"""
import sys, os, json, hashlib, zipfile, re
base, out, dest = sys.argv[1:4]
full = os.path.join(out, 'full'); NAME = 'CA-website-patch-2026-12-23-hover1'
sha = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest()
tree = lambda r: {os.path.relpath(os.path.join(d, f), r): sha(os.path.join(d, f)) for d, _, fs in os.walk(r) for f in fs}
A, B = tree(base), tree(full)
new = sorted(set(B) - set(A)); dele = sorted(set(A) - set(B)); changed = sorted(k for k in B if k in A and A[k] != B[k])
files = sorted(new + changed)
one = lambda L, k: next(x for x in L if x.startswith('assets/' + k + '.'))
O7, N7, OL, NL = one(dele, 'site-7'), one(new, 'site-7'), one(dele, 'load'), one(new, 'load')
# only what is meant to change: two scripts, the loader address in the pages, version.txt
assert sorted([N7, NL]) == new and sorted([O7, OL]) == dele, (new, dele)
rd = lambda r, p: open(os.path.join(r, p), encoding='utf-8', newline='').read()
for f in changed:
    if f == 'version.txt': continue
    assert f.endswith('.html') and rd(base, f).replace(OL, NL) == rd(full, f), f
for f in new: assert f.split('.')[-2] == sha(os.path.join(full, f))[:12], f
pages = [f for f in changed if f.endswith('.html')]
OLD = {N7: O7, NL: OL}
for f in files:   # nothing private, no build traces: never more mentions than the live file has
    t, b = rd(full, f).lower(), rd(base, OLD.get(f, f)).lower()
    for w in ['127.0.0.1', 'co-authored-by', 'anthropic', 'claude', 'test-pass', 'data-nw=']: assert t.count(w) <= b.count(w), (f, w)
listing = '\n'.join(f'  {f}  {os.path.getsize(os.path.join(full, f))}  {sha(os.path.join(full, f))}' for f in files)
README = f"""PATCH 2026-12-23-hover1
Collaborative Architecture website (collaborativearchitecture.com)
On top of 2026-12-23-sectors2 (the version live on 23 December 2026). {len(files)} public files: {len(new)} new scripts, {len(pages)} pages
and version.txt. Nothing for the Resources sign-in or its documents folder.

BEFORE YOU START
https://collaborativearchitecture.com/version.txt must show 2026-12-23-sectors2.

WHAT IT CHANGES
1. The picture that follows the mouse over the titles (Home, Expertise, the discipline and sector pages, the Work index) now
   appears on touch laptops such as a Surface too, whenever a mouse, trackpad or pen is used. Until now the site asked the
   device once, as the page opened, and switched the picture off if the device called itself a touch screen.
2. On such a device only the title under the mouse is crimson.
3. Escape hides the picture.
4. The {len(pages)} pages that run the site's scripts name the new loader, {NL}. That address is the only change
   in them.

NOT TOUCHED
The stylesheet (assets/site-1.25da9e902542.css), every other script, animation and transition, every text, picture and film, the
footer, sitemap.xml, the api folder, _private/, .htaccess, Cloudflare settings. No password or key is in this patch.

HOW TO UPLOAD
1. Copy the contents of "upload" into the web root, keeping the folders and overwriting the existing files.
   Upload the folder "assets" first, then the rest.
2. Purge the Cloudflare cache (Purge Everything).
3. Leave the two files in DELETE.txt for a few days, for visitors with an older page still open; after that they may be
   removed. The folder "undo" is not part of the upload.

CHECK
  A. /version.txt shows 2026-12-23-hover1.
  B. On a laptop with a mouse, /expertise/: pointing at a title shows its picture beside the pointer; it follows the mouse and
     goes when the mouse leaves the title or Escape is pressed. The same on Home and on /work/index/.
  C. On a touch laptop (Surface) with a mouse: the same. The small fixed pictures at the right stay.
  D. On a phone, touching a title opens its page, as before; no floating picture.
  E. The footer of every page is as before: Privacy policy, Ethical framework, Sustainability framework.

TO UNDO
Copy the contents of "undo" into the web root, overwriting, and purge Cloudflare. This works even if the files in DELETE.txt
were removed.

PUBLIC FILES (size in bytes, SHA-256)
{listing}

DELETE.TXT (old file names, no longer used once this patch is live)
""" + '\n'.join('  ' + x for x in dele) + '\n'
STUDIO = """Patch 2026-12-23-hover1: read first (for the studio)

Send the zip to the host as usual. It holds no password or key.

What goes live with it
- The picture that follows the mouse over the titles appears on touch laptops such as your Surface, on Home, Expertise, the
  discipline and sector pages and the Work index. A finger still shows no floating picture.
- On a touch laptop only the title under the mouse turns crimson.
- Escape hides the picture.

What stays as it is
- Every text, picture and page, the footer (Privacy policy, Ethical framework, Sustainability framework), the stylesheet and
  every other animation. The small fixed pictures at the right of the titles stay on touch screens.

After the host has uploaded it, reload the page once if it was already open.
"""
os.makedirs(dest, exist_ok=True); z = os.path.join(dest, NAME + '.zip')
if os.path.exists(z): os.remove(z)
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
    zf.writestr(NAME + '/README-HOST.txt', README.replace('\n', '\r\n'))
    zf.writestr(NAME + '/1 STUDIO - read first.txt', STUDIO.replace('\n', '\r\n'))
    zf.writestr(NAME + '/DELETE.txt', ''.join(x + '\r\n' for x in dele))
    for f in files: zf.write(os.path.join(full, f), NAME + '/upload/' + f)
    for f in sorted(changed + dele): zf.write(os.path.join(base, f), NAME + '/undo/' + f)
with zipfile.ZipFile(z) as zf:
    assert zf.testzip() is None
    print(len(files), 'public files,', len(changed + dele), 'undo files,', len(zf.namelist()), 'entries', os.path.getsize(z), 'bytes ->', z)
