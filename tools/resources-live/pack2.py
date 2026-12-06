#!/usr/bin/env python3
"""Finish the resources2 package (public pages, the restricted areas with their sign-in, the documents): share picture, private-folder
guards, notes, file list with checksums, zip, and the separate private settings file for the studio.
Usage: pack2.py <out dir>   (after build.py, docs.py and the tests)"""
import sys, os, re, json, hashlib, zipfile
from PIL import Image
out = sys.argv[1]; up = os.path.join(out, 'upload'); prv = os.path.join(out, 'private'); NAME = 'CA-website-patch-2026-12-06-resources2'
here = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(here, 'share.png')).convert('RGB'); assert im.size == (1200, 630), im.size
os.makedirs(os.path.join(up, 'img', 'share'), exist_ok=True); im.save(os.path.join(up, 'img', 'share', 'collaborative-methods.jpg'), 'JPEG', quality=86, optimize=True, progressive=True)
R = os.path.join(prv, '_private', 'resources'); assert os.path.isfile(os.path.join(R, 'docs', 'manifest.json'))
open(os.path.join(R, '.htaccess'), 'w').write('Require all denied\nDeny from all\n'); open(os.path.join(R, 'index.html'), 'w').write('')
assert not os.path.exists(os.path.join(R, 'config.php')), 'the settings file never goes into the package'
man = json.load(open(os.path.join(R, 'docs', 'manifest.json')))
def walk(base): return sorted(os.path.relpath(os.path.join(r, f), base).replace(os.sep, '/') for r, _, fs in os.walk(base) for f in fs)
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
pub = [(f, os.path.join(up, f)) for f in walk(up)]; pri = [(f, os.path.join(prv, f)) for f in walk(prv)]
for f, p in pub + pri:   # nothing secret, nothing from the review draft's pretend sign-in
    if f.endswith(('.php', '.js', '.html', '.css', '.md', '.json', '.txt')):
        t = open(p, encoding='utf-8', errors='replace').read()
        for bad in ['MumbaiStudio', 'test-pass', 'claude', 'Claude', 'anthropic']:
            assert bad not in t, (f, bad)
        assert not re.search(r"studio_password'\s*=>\s*'[^']", t), (f, 'a password is written in')
rows = [(f, os.path.getsize(p), sha(p)) for f, p in pub]; total = sum(os.path.getsize(p) for _, p in pub + pri)
docs = '\n'.join(f"  {d['title']:<58} {d['pages']:>3} sheets   {d['file']}" for d in man.values())
host = f"""PATCH 2026-12-06-resources2: the Resources section with its private sign-in
Collaborative Architecture website (collaborativearchitecture.com)
This patch contains everything of patch resources1. If resources1 was not uploaded, upload only this one.
If resources1 was uploaded, upload this one over it: the files of the same name are meant to be replaced.

WHAT THIS IS
  /resources/                          Resources (public)
  /resources/collaborative-methods/    Collaborative Methods (public)
  /resources/access/                   the private areas: sign-in, document lists, document views, the studio's screens
  /api/resources.php                   one new PHP program, beside the site's contact.php and subscribe.php; it uses the site's own api/lib.php
  /_private/resources/                 the documents ({len(man)} PDFs with their sheet pictures) and, later, the program's own records
{len(pub)} public files and {len(pri)} private files, {total // 1048576} MB in all. No database. No new software on the server.

IT REPLACES NO FILE OF THE LIVE SITE
No existing page, script, stylesheet, picture, .htaccess or Cloudflare setting is changed. api/lib.php and api/config.php are not in this patch.
If your upload tool asks to overwrite a file that did not come from patch resources1, stop and tell the studio.

HOW TO UPLOAD
1. Copy the contents of the "upload" folder into the site's web root, keeping the folders:
     upload/resources/  ->  <web root>/resources/
     upload/assets/     ->  <web root>/assets/            (4 files beside the existing ones)
     upload/img/        ->  <web root>/img/               (folder img/resources/, and 1 file in img/share/)
     upload/api/        ->  <web root>/api/               (1 new file: resources.php)
2. Copy the contents of the "private" folder into the web root as well:
     private/_private/resources/  ->  <web root>/_private/resources/
   _private is the site's existing closed folder (the one that holds the form records). If the site keeps that folder somewhere else
   ('storage_dir' in api/config.php), put "resources" inside that folder instead.
3. The web server's PHP user must be able to write in _private/resources/ (same owner and rights as the rest of _private: folders 750, files 640).
4. The studio sends you one small file separately, config.php. Save it as  _private/resources/config.php  (640). It holds the studio's
   sign-in password. Do not put it anywhere else and do not send it on. Until it is there, the studio sign-in answers "not open yet"; that is intended.
5. Only if the site runs on nginx with the site's nginx.conf: that file passes only the listed programs to PHP. Add "resources" to the list:
     location ~ ^/api/(contact|subscribe|vitals|mail-check|resources)\\.php$ {{ ... }}
   and reload nginx. On Apache or LiteSpeed (cPanel) nothing has to be changed.
6. If Cloudflare is set to "Cache Everything" for the whole site, add /api/* as a bypass (it should already be, for the forms).

CHECK AFTER THE UPLOAD (each takes a few seconds)
  A. https://collaborativearchitecture.com/_private/resources/docs/manifest.json
       MUST answer 403 Forbidden (or 404). If this address shows text, the private folder is open to the web:
       delete _private/resources/ at once and tell the studio. Nothing else in this list matters until this is right.
  B. https://collaborativearchitecture.com/api/resources.php?a=check
       must show  "ok":true, "private_folder_writable":true, "documents_listed":{len(man)}, "documents_found":{len(man)}
       and, once the studio's file is in place, "studio_password_set":true and "mail_account_configured":true.
       If you see PHP source text instead, PHP is not running for /api/ (see step 5).
  C. https://collaborativearchitecture.com/resources/                         white and red halves; four links on the red half
  D. https://collaborativearchitecture.com/resources/collaborative-methods/   red cover, the rings of the diagram turn slowly
  E. https://collaborativearchitecture.com/resources/access/                  "Client Resources" with a sign-in form; no error in the browser console
  F. https://collaborativearchitecture.com/                                   unchanged
The studio then signs in and issues a test code; the emails leave through the mail account already set in api/config.php.

OPTIONAL
The program does its housekeeping (weekly report to the studio, replacing an expired unused code once, clearing old records) whenever
somebody uses it. For exact timing you may add a cron job, every 15 minutes:  curl -s https://collaborativearchitecture.com/api/resources.php?a=tick

NOT IN THIS PATCH
The "Resources" entry in the site's menu and on the Home page, and the public addresses in sitemap.xml, llms.txt and llms-full.txt.

TO UNDO
Delete resources/, api/resources.php, _private/resources/, assets/resources.*, assets/resources-access.*, img/resources/ and img/share/collaborative-methods.jpg.
Nothing else was touched.

DOCUMENTS IN _private/resources/docs/ (each folder: file.pdf and the sheet pictures p-01.jpg ...; manifest.json lists them with SHA-256)
{docs}

PUBLIC FILES (size in bytes, SHA-256)
""" + '\n'.join(f'  {f}\n      {n}  {h}' for f, n, h in rows) + '\n'
studio = """Patch 2026-12-06-resources2: read first (for the studio)

Two things go to the host, separately.
1. The zip. It holds no password and no key.
2. The small file "config.php". Open it in a text editor, type the studio password between the two quote marks on the line
   'studio_password', save, and give it to the host privately (not in the same email as the zip). The host saves it in the
   site's closed folder. Without it everything works except the Studio sign-in, which stays closed.

What goes live
- Resources and Collaborative Methods (public), as reviewed.
- Client Resources: Capability Statement, Project Enquiry Form, Ethical Framework.
- Consultant Resources: Architect on Record / Resident Architect (Engagement Framework, Ethical Framework) and
  Consultants / Research Collaborators (Engagement Framework, Ethical Framework).
- Studio Resources: Issue access code, Access register, Access protocol. "Studio documents" shows "To be supplied".

How the sign-in works
- Studio: any collaborativearchitecture.com email with the studio password. The session lasts 12 hours, or 30 minutes without use.
- Everyone else: their email and a 12-character code that a member of the studio issues on "Issue access code". The code is
  emailed to the person with a copy to whoever issued it, and a notice with the person's full details goes to enquiry@. It is
  valid for 24 hours and opens one area only. A new code for the same person cancels the earlier one.
- Five wrong attempts pause that email for 15 minutes and enquiry@ is told. An unused code that expires is replaced once,
  automatically. A report goes to enquiry@ every Monday morning. "End access" on the register stops a person at once.
- Documents are shown as page pictures and downloaded as the PDF, through links that work for 15 minutes for that person only.
  The quote page is left out of the page view and kept in the PDF.

What is not built yet (the Access protocol page says so in its first section)
- A screen to upload or replace documents: for now a document changes by a patch like this one.
- Automatic malware scanning of documents and the weekly re-scan.
- The Roles screen for the coordinator and the deputy. Any signed-in member of the studio can issue a code and end access.
- A confirmation step by email for the person issuing a code (still to be decided).
- The "Resources" entry in the menu and on Home, the sitemap and the AI-assistant files: these need the live site's own files.

What could not be tested from here
The program was tested on a copy of the site's own form programs, with a test mail server. The live server could not be
reached, so three things are confirmed only after the upload: that PHP runs the new program, that it can write in the closed
folder, and that the emails arrive. The host's check B shows the first two; a test code to your own address shows the third.

First use
1. Open collaborativearchitecture.com/resources/access/#studio and sign in.
2. Issue a code to an address of your own that is not a studio address, under Client Resources.
3. Check the three emails (invitation, your copy, notice to enquiry@), sign in with the code, open and download one document.
4. End that access on the Access register.
"""
cfg = """<?php
/* Collaborative Architecture website: private settings of the Resources sign-in.
   Save this file as  _private/resources/config.php  in the site's closed folder. Never place it in a public folder or in a patch.
   Type the studio password between the quote marks. Use a backslash before any quote mark or backslash inside the password. */
return [
    'studio_password' => '',
];
"""
open(os.path.join(out, 'README-HOST.txt'), 'w', encoding='utf-8', newline='\r\n').write(host)
open(os.path.join(out, '1 STUDIO - read first.txt'), 'w', encoding='utf-8', newline='\r\n').write(studio)
open(os.path.join(out, 'config.php'), 'w', encoding='utf-8', newline='\n').write(cfg)
z = os.path.join(out, NAME + '.zip')
with zipfile.ZipFile(z, 'w') as zf:
    for n in ['1 STUDIO - read first.txt', 'README-HOST.txt']: zf.write(os.path.join(out, n), NAME + '/' + n, zipfile.ZIP_DEFLATED)
    for f, p in pub: zf.write(p, NAME + '/upload/' + f, zipfile.ZIP_STORED if f.endswith(('.webp', '.jpg', '.png')) else zipfile.ZIP_DEFLATED)
    for f, p in pri: zf.write(p, NAME + '/private/' + f, zipfile.ZIP_STORED if f.endswith('.jpg') else zipfile.ZIP_DEFLATED)
print(len(pub), 'public,', len(pri), 'private files,', total // 1048576, 'MB; zip', os.path.getsize(z) // 1048576, 'MB ->', z)
