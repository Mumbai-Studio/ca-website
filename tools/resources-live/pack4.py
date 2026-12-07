#!/usr/bin/env python3
"""Small follow-up patch: only the files that differ from the patch before it. Usage: pack4.py <new out dir> <previous out dir> <name>"""
import sys, os, hashlib, zipfile, filecmp
new, old, NAME = sys.argv[1:4]; nu, ou = os.path.join(new, 'upload'), os.path.join(old, 'upload')
walk = lambda b: sorted(os.path.relpath(os.path.join(r, f), b).replace(os.sep, '/') for r, _, fs in os.walk(b) for f in fs)
N, O = walk(nu), set(walk(ou))
ch = [f for f in N if f not in O or not filecmp.cmp(os.path.join(nu, f), os.path.join(ou, f), shallow=False)]
gone = sorted(f for f in O if f not in set(N) and f.startswith('assets/'))
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
for f in ch:
    if f.endswith(('.html', '.js', '.css', '.md', '.txt')):
        t = open(os.path.join(nu, f), encoding='utf-8', errors='replace').read()
        for bad in ['MumbaiStudio', 'test-pass']: assert bad not in t, (f, bad)
rows = '\n'.join(f'  {f}\n      {os.path.getsize(os.path.join(nu, f))}  {sha(os.path.join(nu, f))}' for f in ch)
readme = f"""PATCH {NAME.replace('CA-website-patch-', '')}
Collaborative Architecture website (collaborativearchitecture.com)
A small patch on top of 2026-12-06-resources3. {len(ch)} files, public pages only.

BEFORE YOU START
https://collaborativearchitecture.com/version.txt must show 2026-12-06-resources3.

WHAT IT CHANGES
1. Collaborative Methods (/resources/collaborative-methods/), on phones: the six pictures of the two pathways are shown
   upright, in the crops approved for the website on phones. Six small pictures are added for this (img/resources/*-m.webp).
2. The same page, all screens: the pictures keep their intended proportion. (They were stretched taller than designed
   because of a missing style rule; one rule is added.)
3. Resources (/resources/): one sentence reworded ("Access to the private resources is by authorization. ...").
4. The stylesheet and the script of the Resources pages get new file names, so the three Resources pages name the new files.
   llms-full.txt carries the reworded sentence. version.txt.

NOT TOUCHED
The sign-in program (api/resources.php), the closed folder _private/, the settings file, every other page of the site, the
site's own stylesheet and scripts, .htaccess. The folder permission still open from the earlier note is a separate matter:
this patch neither fixes nor affects it.

HOW TO UPLOAD
1. Copy the contents of "upload" into the web root, keeping the folders and overwriting the existing files.
2. Purge the Cloudflare cache (Purge Everything).
3. Afterwards the files in DELETE.txt may be removed. Leaving them does no harm.

CHECK
  A. /version.txt shows {NAME.replace('CA-website-patch-', '')}.
  B. /resources/collaborative-methods/ on a phone: under "Two principal engagement pathways" the two pictures are upright
     and fill most of the screen. On a desktop they are wide (16:9), side by side.
  C. The "4 Principles" pictures are wide (16:9) on every screen.
  D. /resources/ reads "Access to the private resources is by authorization."
  E. /resources/access/ still shows the sign-in form; no error in the browser console on the three pages.

TO UNDO
Upload patch 2026-12-06-resources3 again and purge Cloudflare.

FILES (size in bytes, SHA-256)
{rows}
"""
open(os.path.join(new, 'README-HOST.txt'), 'w', encoding='utf-8', newline='\r\n').write(readme)
open(os.path.join(new, 'DELETE.txt'), 'w', encoding='utf-8').write(''.join(g + '\n' for g in gone))
z = os.path.join(new, NAME + '.zip')
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
    for n in ['README-HOST.txt', 'DELETE.txt']: zf.write(os.path.join(new, n), NAME + '/' + n)
    for f in ch: zf.write(os.path.join(nu, f), NAME + '/upload/' + f)
print(len(ch), 'files', os.path.getsize(z) // 1024, 'KB'); print('\n'.join(ch)); print('DELETE', gone)
