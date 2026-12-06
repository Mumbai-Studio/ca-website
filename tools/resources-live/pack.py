#!/usr/bin/env python3
"""Finish the resources1 package: share picture, host and studio notes, file list with checksums, zip.
Usage: pack.py <out dir>   (after build.py and check.py test)"""
import sys, os, json, hashlib, zipfile
from PIL import Image
out = sys.argv[1]; up = os.path.join(out, 'upload'); NAME = 'CA-website-patch-2026-12-06-resources1'
im = Image.open(os.path.join(out, 'work', 'share.png')).convert('RGB'); assert im.size == (1200, 630), im.size
os.makedirs(os.path.join(up, 'img', 'share'), exist_ok=True); im.save(os.path.join(up, 'img', 'share', 'collaborative-methods.jpg'), 'JPEG', quality=86, optimize=True, progressive=True)
files = sorted(os.path.relpath(os.path.join(r, f), up).replace(os.sep, '/') for r, _, fs in os.walk(up) for f in fs)
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
rows = [(f, os.path.getsize(os.path.join(up, f)), sha(os.path.join(up, f))) for f in files]
total = sum(r[1] for r in rows)
host = f"""PATCH 2026-12-06-resources1: two new pages, new files only
Collaborative Architecture website (collaborativearchitecture.com)

WHAT THIS IS
Two new pages:
  /resources/                          Resources
  /resources/collaborative-methods/    Collaborative Methods
with their own stylesheet, script and pictures. {len(rows)} files, {total // 1024} KB in all.

THIS PATCH ADDS FILES. IT REPLACES NOTHING.
No existing page, script, stylesheet, picture, .htaccess, nginx or Cloudflare setting is changed. Every file name below is new.
If your upload tool asks to overwrite a file, stop and tell the studio: that would mean the live site differs from what we expect.

HOW TO UPLOAD
1. Copy the contents of the "upload" folder into the site's web root, keeping the folders:
     upload/resources/  ->  <web root>/resources/         (new folder)
     upload/assets/     ->  <web root>/assets/            (2 new files beside the existing ones)
     upload/img/        ->  <web root>/img/               (new folder img/resources/, and 1 new file in img/share/)
2. No server restart, no configuration change and no cache purge is needed: the addresses are new.

CHECK AFTER THE UPLOAD
  https://collaborativearchitecture.com/resources/                         opens, white and red halves, "Collaborative Methods" link
  https://collaborativearchitecture.com/resources/collaborative-methods/   opens on a red cover, the rings of the diagram turn slowly
  https://collaborativearchitecture.com/resources/index.md                 opens as plain text
  https://collaborativearchitecture.com/                                   unchanged
  In the browser console of the two new pages there must be no error, and no Content-Security-Policy message.
  The pages use the site's own /fonts/ca-fonts.css, /img/logo-224.png, /favicon.ico and /apple-touch-icon.png, as /design-snippet/ does.

NOT IN THIS PATCH (will come in a later one)
  The "Resources" entry in the site's menu and on the Home page, and the two addresses in sitemap.xml, llms.txt and llms-full.txt.
  Until then the pages are reached by their addresses only.

TO UNDO
Delete the files listed below. Nothing else was touched.

FILES (size in bytes, SHA-256)
""" + '\n'.join(f'  {f}\n      {n}  {h}' for f, n, h in rows) + '\n'
studio = """Patch 2026-12-06-resources1: read first (for the studio)

Send the zip to the host as usual. It holds no password or key.

What goes live with it
- Resources (the page with the title "How we build exceptional partnerships that advance design innovation").
- Collaborative Methods, as reviewed on 6 December: red cover with the turning rings, Collaborative Ethos with the 4 Principles,
  Mapping with the line diagram and the two pathways, and "Design beyond the brief".
- "Contact the studio" opens the Contact page, where the Mumbai studio is the one chosen.

What does not go live with it
- Client Resources, Consultant Resources and Studio Resources. On the Resources page they are listed under "Restricted | By
  authorization" and are not links. The sign-in is not built yet; the one in the review draft opens with any email and code, so
  it was left out on purpose. The documents (Capability Statement, engagement frameworks, Project Enquiry Form, Ethical
  Framework) are not in this package.
- The "Resources" entry in the menu and on Home, and the entries in the sitemap and the AI-assistant files. These need the
  live site's own files, which were not available when this package was made. Until that patch, the two pages can be opened
  and shared by their addresses, and search engines find them once they are linked.

Why this cannot disturb the live site
- Every file is new. Nothing live is replaced, so no existing page, animation or loading time changes.
- The two pages do not load the site's scripts, and no other page loads theirs.

After the host has uploaded
- Open the two addresses on a laptop and a phone.
- Tell me, and I will prepare the menu, Home, sitemap and AI-file patch once the live files are available.
"""
open(os.path.join(out, 'README-HOST.txt'), 'w', encoding='utf-8', newline='\r\n').write(host)
open(os.path.join(out, '1 STUDIO - read first.txt'), 'w', encoding='utf-8', newline='\r\n').write(studio)
z = os.path.join(out, NAME + '.zip')
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
    for n in ['1 STUDIO - read first.txt', 'README-HOST.txt']: zf.write(os.path.join(out, n), NAME + '/' + n)
    for f in files: zf.write(os.path.join(up, f), NAME + '/upload/' + f)
print(len(rows), 'files', total // 1024, 'KB; zip', os.path.getsize(z) // 1024, 'KB ->', z)
