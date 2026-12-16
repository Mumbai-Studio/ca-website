#!/usr/bin/env python3
"""Package patch 2026-12-16-project1 for the host: upload/, the documents folder of the sign-in, README-HOST.txt, DELETE.txt, zip.
Usage: pack_project1.py <build out dir> <package dir>"""
import sys, os, re, json, hashlib, shutil, zipfile
OUT, PKG = sys.argv[1:3]
NAME = 'CA-website-patch-2026-12-16-project1'
B = json.load(open(os.path.join(OUT, 'build.json')))
root = os.path.join(PKG, NAME); shutil.rmtree(root, ignore_errors=True); os.makedirs(root)
shutil.copytree(os.path.join(OUT, 'upload'), os.path.join(root, 'upload'))
shutil.copytree(os.path.join(OUT, 'private', '_private', 'resources', 'docs'), os.path.join(root, 'private', '_private', 'resources', 'docs'))
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
def walk(base): return sorted(os.path.relpath(os.path.join(r, f), base).replace(os.sep, '/') for r, _, fs in os.walk(base) for f in fs)
up = os.path.join(root, 'upload'); pv = os.path.join(root, 'private')
pub = walk(up); pri = walk(pv)
for rel, base in [(f, up) for f in pub] + [(f, pv) for f in pri]:     # nothing secret, nothing from the test site
    p = os.path.join(base, rel)
    if rel.endswith(('.php', '.js', '.html', '.css', '.md', '.json', '.txt', '.xml')):
        t = open(p, encoding='utf-8', errors='replace').read()
        t = re.sub(r'ClaudeBot|Claude-User|Claude-SearchBot|anthropic-ai', '', t)   # the live site's list of crawlers, on every page
        for bad in ['MumbaiStudio', 'test-pass', 'localhost:8771', 'anthropic', 'Claude']:
            assert bad not in t, (rel, bad)
        assert not re.search(r"studio_password'\s*=>\s*'[^']", t), (rel, 'a password is written in')
    assert not rel.endswith('config.php'), rel
man = json.load(open(os.path.join(pv, '_private', 'resources', 'docs', 'manifest.json'), encoding='utf-8'))
for id, d in man.items():
    assert os.path.isfile(os.path.join(pv, '_private', 'resources', 'docs', id, d['file'])), id
open(os.path.join(root, 'DELETE.txt'), 'w', encoding='utf-8', newline='\n').write(''.join('assets/' + n + '\n' for n in B['old']))
live = '/home/claude/live/upload'
new = [f for f in pub if not os.path.exists(os.path.join(live, f))]
pages = [f for f in pub if f.endswith('.html')]
files = '\n'.join(f'  {f}  {os.path.getsize(os.path.join(up, f))}  {sha(os.path.join(up, f))}' for f in pub)
pfiles = '\n'.join(f'  {f}  {os.path.getsize(os.path.join(pv, f))}  {sha(os.path.join(pv, f))}' for f in pri)
docs = '\n'.join(f"     {d['code'] if d.get('code') else '':<22}{d['title']}" for id, d in man.items() if id not in ('capability', 'enquiry', 'aor', 'consultants'))
host = f"""PATCH 2026-12-16-project1
Collaborative Architecture website (collaborativearchitecture.com)
On top of 2026-12-10-combined1 (live now). {len(pub)} public files ({len(new)} new, {len(pub) - len(new)} replaced) and the documents
folder of the Resources sign-in ({len(pri)} files).

BEFORE YOU START
https://collaborativearchitecture.com/version.txt must show 2026-12-10-combined1.

WHAT IT CHANGES
1. Footer of every page: "Sustainability framework" below "Ethical framework" (and above "Cookie settings"). It opens the
   new page /resources/sustainability-framework/. In each page this one footer line is the only change; the Resources pages
   also name the new Resources stylesheet.
2. New public page /resources/sustainability-framework/ (the studio's Sustainability Framework Statement as a web page,
   with the site's header and footer), added to sitemap.xml, llms.txt and llms-full.txt.
3. /resources/ethical-framework/: the new edition of the Ethical Framework. The header now gets its white bar when it
   comes back on scrolling up, as on the other pages (until now the logo ran over the text).
4. /resources/: a fourth entry, "Project Resources", between Consultant Resources and Studio Resources.
5. Resources sign-in: four new restricted areas under Project Resources (Client, Consultant, Contracting Agency, Supplier /
   Vendor). Each opens only with an access code issued for that area; a Client or Consultant Resources code does not open
   them. The studio issues these codes from "Issue access code", as it does now. This is in api/resources.php (replaced)
   and the sign-in script and Resources stylesheets, which have new file names.
6. Documents of the sign-in ({len(man)} in all). New or replaced:
{docs}
   The Capability Statement, Project Enquiry Form and the two engagement frameworks are unchanged.
7. version.txt.

NOT TOUCHED
The site's own stylesheet and scripts, every picture and film, api/lib.php, api/config.php, contact.php, subscribe.php,
the sign-in settings and records in _private/resources/ (config.php, codes, logs), .htaccess, Cloudflare settings.
Access codes already issued for Client, Consultant and Studio Resources keep working. No password or key is in this patch.

HOW TO UPLOAD
1. Keep a copy of api/resources.php and of the folder _private/resources/docs/ (for undoing).
2. Copy the contents of "upload" into the web root, keeping the folders and overwriting the existing files.
3. Documents of the sign-in: in the site's closed folder, delete the folder  _private/resources/docs/  and put in its place
   the folder  private/_private/resources/docs/  from this patch (so: <web root>/_private/resources/docs/).
   Only "docs" is replaced. Do not touch config.php or anything else in _private/resources/.
   Same owner and rights as before (folders 750, files 640).
4. Purge the Cloudflare cache (Purge Everything).
5. Afterwards the files in DELETE.txt may be removed. Leaving them does no harm.

CHECK
  A. /version.txt shows 2026-12-16-project1.
  B. Any page, at the foot: "Sustainability framework" under "Ethical framework". Click it: the Sustainability Framework
     page opens, runs to "15. Governance and review", the annexures and the endorsement, and ends with the footer.
  C. /resources/ethical-framework/ and /resources/sustainability-framework/: scroll well down, then up a little. The header
     comes back on a white bar and the logo does not run over the text. Same on a phone.
  D. /api/resources.php?a=check shows "documents_listed":{len(man)},"documents_found":{len(man)} and "private_folder_writable":true.
  E. /_private/resources/docs/manifest.json still answers 403 (or 404).
  F. /resources/ lists Client, Consultant, Project and Studio Resources. /resources/access/#project shows the four parts.
  G. Not signed in, /resources/access/#doc-sustain lands on Project Resources with a note asking to sign in first.
  The studio will check the new areas with codes of its own (issue a code, sign in, open and download the documents).

TO UNDO
Upload patch 2026-12-10-combined1 again for the public files, put back the copies of api/resources.php and of
_private/resources/docs/ from step 1, and purge Cloudflare. Then remove resources/sustainability-framework/.

PUBLIC FILES (size in bytes, SHA-256)
{files}

DOCUMENTS FOLDER, _private/resources/docs/ (size in bytes, SHA-256)
{pfiles}
"""
open(os.path.join(root, 'README-HOST.txt'), 'w', encoding='utf-8', newline='\r\n').write(host)
z = os.path.join(PKG, NAME + '.zip')
if os.path.exists(z): os.remove(z)
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
    for f in walk(root):
        p = os.path.join(root, f); zi = zipfile.ZipInfo(NAME + '/' + f, date_time=(2026, 12, 16, 12, 0, 0))
        zi.compress_type = zipfile.ZIP_DEFLATED; zi.external_attr = 0o644 << 16
        zf.writestr(zi, open(p, 'rb').read())
print(z, round(os.path.getsize(z) / 1e6, 1), 'MB;', len(pub), 'public files,', len(new), 'new;', len(pri), 'document files')
