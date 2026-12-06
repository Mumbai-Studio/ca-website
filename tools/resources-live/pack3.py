#!/usr/bin/env python3
"""Finish the resources2 package (public pages, the restricted areas with their sign-in, the documents): share picture, private-folder
guards, notes, file list with checksums, zip, and the separate private settings file for the studio.
Usage: pack2.py <out dir>   (after build.py, docs.py and the tests)"""
import sys, os, re, json, hashlib, zipfile
from PIL import Image
out = sys.argv[1]; up = os.path.join(out, 'upload'); prv = os.path.join(out, 'private'); NAME = 'CA-website-patch-2026-12-06-resources3'; BASE = sys.argv[2]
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
        for bad in (['MumbaiStudio', 'test-pass', 'claude', 'Claude', 'anthropic'] if f.startswith(('resources/', 'api/', 'assets/resources')) else ['MumbaiStudio', 'test-pass']):
            assert bad not in t, (f, bad)
        assert not re.search(r"studio_password'\s*=>\s*'[^']", t), (f, 'a password is written in')
rows = [(f, os.path.getsize(p), sha(p)) for f, p in pub]; total = sum(os.path.getsize(p) for _, p in pub + pri)
docs = '\n'.join(f"  {d['title']:<58} {d['pages']:>3} sheets   {d['file']}" for d in man.values())
sp = json.load(open(os.path.join(out, 'site-patch.json')))
ng = open(os.path.join(BASE, 'nginx.conf'), encoding='utf-8').read(); a = '(contact|subscribe|vitals|mail-check)'; assert ng.count(a) == 1
open(os.path.join(out, 'nginx.conf'), 'w', encoding='utf-8').write(ng.replace(a, '(contact|subscribe|vitals|mail-check|resources)'))
open(os.path.join(out, 'DELETE.txt'), 'w', encoding='utf-8').write(''.join('assets/' + n + '\n' for n in sp['old']))
new = [r for r in rows if not os.path.exists(os.path.join(BASE, 'upload', r[0]))]; rep = [r for r in rows if os.path.exists(os.path.join(BASE, 'upload', r[0]))]
host = f"""PATCH 2026-12-06-resources3: the Resources section, complete
Collaborative Architecture website (collaborativearchitecture.com)
One patch. It contains patches resources1 and resources2 (neither needs to be uploaded) and sits on top of version {sp['base_version']}
(with or without the api-only patches sender1 / sender2: the api files other than resources.php are not touched).

BEFORE YOU START
Open https://collaborativearchitecture.com/version.txt. It must show 2026-12-01-press1, 2026-12-02-sender1 or 2026-12-03-sender2.
If it shows anything else, stop and tell the studio: the pages in this patch were made from press1.

WHAT IT DOES
  New:      /resources/  and  /resources/collaborative-methods/   (public pages)
            /resources/access/     the private areas: sign-in, document lists, document views, the studio's "Issue access code"
            /api/resources.php     one PHP program beside contact.php and subscribe.php; it uses the site's own api/lib.php
            /_private/resources/   the documents ({len(man)} PDFs with their page pictures) and, later, the program's own records
  Changed:  "Resources" is added to the menu of every page (after News, before Contact) and to Home's "Go to" list.
            That is one line in each of the {len(sp['pages'])} pages, plus the script that draws Home ({sp['new'][0]}, was {sp['old'][0]})
            and the loader that names it ({sp['new'][1]}, was {sp['old'][1]}). Nothing else in the pages or scripts differs.
            sitemap.xml, llms.txt, llms-full.txt: the two public addresses are added. version.txt.
  Not touched: the stylesheet, every other script, pictures, films, .htaccess, _headers, _redirects, api/lib.php, api/config.php, Cloudflare settings.
{len(new)} new and {len(rep)} replaced public files, {len(pri)} private files, {total // 1048576} MB in all. No database, no new software.

HOW TO UPLOAD
1. Copy the CONTENTS of "upload" into the web root, keeping the folders and overwriting the existing files.
2. Copy the contents of "private" into the web root as well:   private/_private/resources/  ->  <web root>/_private/resources/
   _private is the site's existing closed folder (the form records are in it). If the site keeps it elsewhere ('storage_dir' in
   api/config.php), put "resources" inside that folder instead.
3. The PHP user must be able to write in _private/resources/ (same owner and rights as the rest of _private: folders 750, files 640).
4. The studio sends one small file separately: config.php. Save it as  _private/resources/config.php  (640). It holds the studio's
   sign-in password. Never put it in a public folder. Until it is there the studio sign-in answers "not set up yet"; that is intended.
5. nginx only: the site's nginx.conf passes only listed programs to PHP. The nginx.conf in this package is the live one with
   "resources" added to that list (one word); install it and reload. On Apache / LiteSpeed (cPanel) nothing changes.
6. Purge the Cloudflare cache (Purge Everything), as after every upload.
7. Afterwards the two files in DELETE.txt may be removed (the old Home script and loader). Leaving them does no harm.

CHECK AFTER THE UPLOAD
  A. https://collaborativearchitecture.com/_private/resources/docs/manifest.json
       MUST answer 403 Forbidden (or 404). If it shows text, the closed folder is open to the web: delete _private/resources/
       at once and tell the studio. Nothing else matters until this is right.
  B. https://collaborativearchitecture.com/api/resources.php?a=check
       must show "ok":true, "private_folder_writable":true, "documents_listed":{len(man)}, "documents_found":{len(man)}; and with the studio's
       file in place "studio_password_set":true and "mail_account_configured":true. PHP source text instead means step 5.
  C. https://collaborativearchitecture.com/version.txt shows 2026-12-06-resources3.
  D. Any page: open the menu. "Resources" stands between News and Contact and opens /resources/.
  E. Home: after the red Awards page, the "Go to" list has Resources before Contact. The opening animation, the films and the
     scrolling behave as before.
  F. /resources/collaborative-methods/ opens on a red cover with slowly turning rings; /resources/access/ shows a sign-in form.
  G. No error and no Content-Security-Policy message in the browser console on Home, one project page and the three new pages.

OPTIONAL
A cron job every 15 minutes keeps the weekly report and the housekeeping on time even when nobody uses the pages:
  curl -s https://collaborativearchitecture.com/api/resources.php?a=tick

TO UNDO
Upload patch 2026-12-01-press1 again (pages, script, loader, sitemap, llms files, version), purge Cloudflare, and delete resources/,
api/resources.php, _private/resources/, assets/resources.*, assets/resources-access.*, img/resources/, img/share/collaborative-methods.jpg.

DOCUMENTS IN _private/resources/docs/ (each folder: file.pdf and the page pictures; manifest.json lists them with SHA-256)
{docs}

NEW PUBLIC FILES (size in bytes, SHA-256)
""" + '\n'.join(f'  {f}\n      {n}  {h}' for f, n, h in new) + f"""

REPLACED PUBLIC FILES: the {len(sp['pages'])} pages (every .html except design-snippet/), sitemap.xml, llms.txt, llms-full.txt, version.txt
"""
studio = """Patch 2026-12-06-resources3: read first (for the studio)

This is the one patch. It replaces resources1 and resources2; send only this.

Two things go to the host, separately.
1. The zip. It holds no password and no key.
2. The small file "config.php". Open it in a text editor, type the studio password between the two quote marks, save, and give
   it to the host privately (not in the same email as the zip). Without it everything works except the Studio sign-in.

What goes live
- "Resources" in the menu of every page (after News, before Contact) and in Home's "Go to" list (after Studio Now, before Contact).
- Resources and Collaborative Methods (public), in the sitemap and the files for AI assistants.
- Client Resources: Capability Statement, Project Enquiry Form, Ethical Framework.
- Consultant Resources: Architect on Record / Resident Architect (Engagement Framework, Ethical Framework) and
  Consultants / Research Collaborators (Engagement Framework, Ethical Framework).
- Studio Resources: "Issue access code", and the studio's own documents for the team ("To be supplied" until you give them).
  There is no register, roles, protocol or upload page: the studio's task here is to issue codes.

How the sign-in works
- Studio: any collaborativearchitecture.com email with the studio password. 12 hours at most, 30 minutes without use.
- Everyone else: their email and a 12-character code issued on "Issue access code". The code is emailed to the person with a
  copy to whoever issued it; a notice with the person's full details goes to enquiry@. Valid 24 hours, one area only; a new
  code for the same person cancels the earlier one.
- Five wrong attempts pause that email for 15 minutes and enquiry@ is told. An unused code that expires is replaced once,
  automatically. enquiry@ gets a notice at each sign-in and a report every Monday morning (sign-ins, downloads by email and time).
- Documents are shown as page pictures and downloaded as the PDF through links that work for 15 minutes for that person only.
  Every download is checked against the file's recorded fingerprint. The quote page is left out of the page view, kept in the PDF.

Studio documents, and changes to any document
Send the PDFs; they are added or replaced by a small patch like this one. Nothing is uploaded through the website.

The one visible change to the existing site
The menu gets an eighth line. On a short laptop screen (1280 x 720) the last small links of the menu (Instagram, LinkedIn) now
sit just below the edge and are reached by scrolling the menu, which already scrolled at that size. Larger screens and phones
show everything as before.

What could not be tested from here
The live server could not be reached. The program was tested on a copy of the site's own form programs with a test mail server,
and the pages were made from the last full package sent to the host (1 December, press1). Confirmed only after the upload: that
PHP runs the new program, that it can write in the closed folder, that the emails arrive, and that the live pages are the
press1 pages (the host checks version.txt first).

First use
1. Open collaborativearchitecture.com/resources/access/#studio and sign in.
2. Issue a code to an address of your own that is not a studio address, under Client Resources.
3. Check the three emails (invitation, your copy, notice to enquiry@), sign in with the code, open and download one document.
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
    for n in ['1 STUDIO - read first.txt', 'README-HOST.txt', 'nginx.conf', 'DELETE.txt']: zf.write(os.path.join(out, n), NAME + '/' + n, zipfile.ZIP_DEFLATED)
    for f, p in pub: zf.write(p, NAME + '/upload/' + f, zipfile.ZIP_STORED if f.endswith(('.webp', '.jpg', '.png')) else zipfile.ZIP_DEFLATED)
    for f, p in pri: zf.write(p, NAME + '/private/' + f, zipfile.ZIP_STORED if f.endswith('.jpg') else zipfile.ZIP_DEFLATED)
print(len(pub), 'public,', len(pri), 'private files,', total // 1048576, 'MB; zip', os.path.getsize(z) // 1048576, 'MB ->', z)
