#!/usr/bin/env python3
"""Packs live patch 2026-12-23-sectors2 (built by make_patch_sectors2.py) into the zip for the host.
Usage: pack_sectors2.py <build out dir> <zip folder>"""
import sys, os, json, hashlib, zipfile, re
out, dest = sys.argv[1:3]
NAME = 'CA-website-patch-2026-12-23-sectors2'
r = json.load(open(os.path.join(out, 'report.json')))
up = os.path.join(out, 'upload'); priv = os.path.join(out, 'private')
base = '/home/claude/live/origin'
sha = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest()
files = sorted(r['files']); new = [f for f in files if not os.path.isfile(os.path.join(base, f))]
PRIV = ['_private/resources/docs/manifest.json']
for f in files: assert os.path.isfile(os.path.join(up, f)), f
for f in PRIV: assert os.path.isfile(os.path.join(priv, f)), f
# nothing private, no build traces
OLDN = {r['assets_new'][k]: r['assets_old'][k] for k in r['assets_new']}
_e = open(os.path.join(base, 'expertise/educational/index.html'), encoding='utf-8').read().lower()
REF = {w: _e.count(w) for w in ['anthropic', 'claude.ai']}   # a new page is measured against its live sibling
for d, _, fs in [*os.walk(up), *os.walk(priv)]:
    for f in fs:
        if not f.endswith(('.html', '.js', '.php', '.json', '.md', '.txt', '.xml')) or f == 'report.json': continue
        t = open(os.path.join(d, f), encoding='utf-8', errors='replace').read().lower()
        for w in ['127.0.0.1', 'co-authored-by', 'anthropic', 'claude.ai', 'test-pass', 'data-nw=']:
            rel = os.path.relpath(os.path.join(d, f), up); b0 = os.path.join(base, OLDN.get(rel, rel))   # crawler names are in the live pages' own bot list
            n0 = open(b0, encoding='utf-8', errors='replace').read().lower().count(w) if os.path.isfile(b0) else (REF if f.endswith('.html') else {}).get(w, 0)
            assert t.count(w) <= n0, (rel, w, t.count(w), n0)

listing = '\n'.join(f'  {f}  {os.path.getsize(os.path.join(up, f))}  {sha(os.path.join(up, f))}' for f in files)
plisting = '\n'.join(f'  {f}  {os.path.getsize(os.path.join(priv, f))}  {sha(os.path.join(priv, f))}' for f in PRIV)
dele = open(os.path.join(out, 'DELETE.txt')).read().split()
README = f"""PATCH 2026-12-23-sectors2
Collaborative Architecture website (collaborativearchitecture.com)
On top of 2026-12-17-project3 (the version live on 23 December 2026). {len(files)} public files ({len(new)} new,
{len(files) - len(new)} replaced) and one file of the Resources sign-in documents folder.

BEFORE YOU START
https://collaborativearchitecture.com/version.txt must show 2026-12-17-project3.

WHAT IT CHANGES
1. Expertise, a new sector: "Cultural and Historical Assets", a new page at /expertise/cultural-and-historical-assets/
   (with its Markdown copy index.md), listed under "Sectoral expertise" on Home and on the Expertise page and under "Other
   sectors" on the six sector pages, placed above "Real Estate Developments", which stays last.
2. "Real Estate and Developers" is now shown as "Real Estate Developments". Its address is unchanged
   (/expertise/real-estate-and-developers/).
3. Three new pictures, the new sector's thumbnail: img/sectors/cultural-and-historical-assets.webp, -800.webp, -w800.webp.
4. Resources sign-in: the Responsibility Matrix section "Cultural Assets" is now shown as "Cultural and Historical Assets"
   (api/resources.php replaced; the sign-in script has a new file name; manifest.json in the documents folder replaced).
   Its internal keys are unchanged, so access codes and second keys already issued keep working.
5. Every page that runs the site's scripts names the new loader, assets/load.78bda5721476.js (and the access page the new
   sign-in script). In those pages this is the only change, apart from the pages in 1 and 2.
6. sitemap.xml (the new page, and today's date on the eight pages that changed), llms.txt, llms-full.txt, index.md,
   expertise/index.md, expertise/real-estate-and-developers/index.md, version.txt.

NOT TOUCHED
The stylesheet (assets/site-1.25da9e902542.css), every animation and transition, every other picture and film, every other
document of the sign-in, api/lib.php, api/config.php, contact.php, subscribe.php, the sign-in settings and records in
_private/resources/ (config.php, codes, logs), .htaccess, Cloudflare settings. No password or key is in this patch.

HOW TO UPLOAD
1. Keep a copy of api/resources.php and of _private/resources/docs/manifest.json (for undoing).
2. Copy the contents of "upload" into the web root, keeping the folders and overwriting the existing files.
3. Copy the one file  private/_private/resources/docs/manifest.json  over  <web root>/_private/resources/docs/manifest.json.
   Only this file: do not replace the docs folder, and do not touch config.php or anything else in _private/resources/.
   Same owner and rights as before (file 640).
4. Purge the Cloudflare cache (Purge Everything).
5. Leave the files in DELETE.txt for a few days, for visitors with an older page still open; after that they may be removed.
   The folder "undo" is not part of the upload.

CHECK
  A. /version.txt shows 2026-12-23-sectors2.
  B. /expertise/: under "Sectoral expertise", seven sectors, the last two "Cultural and Historical Assets" and
     "Real Estate Developments". The same seven on Home, in the Expertise block.
  C. /expertise/cultural-and-historical-assets/: the heading "Cultural and Historical Assets", "Extending the significance of
     each place", the introduction beginning "The Studio approaches", one link "Projects", the two projects Urnes Stave
     Heritage Center and Musi River Regeneration, and "Other sectors". It has no Perspectives or In the press section.
  D. On a phone, Home and /expertise/ show a red map as the thumbnail beside "Cultural and Historical Assets"; on a laptop,
     pointing at that row shows the map.
  E. The footer of every page is as before: Privacy policy, Ethical framework, Sustainability framework.
  F. /api/resources.php?a=check still shows "documents_listed":32,"documents_found":32.
  The studio will check the renamed Responsibility Matrix section with a code and a second key of its own.

TO UNDO
Copy the contents of "undo" into the web root, overwriting (the live files this patch replaces, and the old scripts of
DELETE.txt), put back your two copies from step 1, remove the folders expertise/cultural-and-historical-assets/ and
img/sectors/, and purge Cloudflare. This works even if the files in DELETE.txt were removed.

PUBLIC FILES (size in bytes, SHA-256)
{listing}

DOCUMENTS FOLDER FILE (size in bytes, SHA-256)
{plisting}

DELETE.TXT (old file names, no longer used once this patch is live)
""" + '\n'.join('  ' + x for x in dele) + '\n'
STUDIO = """Patch 2026-12-23-sectors2: read first (for the studio)

Send the zip to the host as usual. It holds no password or key.

What goes live with it
- Expertise: the new sector "Cultural and Historical Assets", with your introduction ("The Studio approaches ..."), the
  statement "Extending the significance of each place" and two projects, Urnes Stave Heritage Center and Musi River
  Regeneration. It sits above "Real Estate Developments", which stays last, on Home, the Expertise page and every sector
  page. The page shows Projects only, because it has no perspectives or press yet.
- Its thumbnail for the time being: the red map from historical_Assets.pdf. The January picture
  comes as a small patch with new file names, so that no browser keeps showing the map from its cache.
- "Real Estate and Developers" reads "Real Estate Developments". Its address and search title stay, so Google keeps the page.
- Resources sign-in: the Responsibility Matrix section is called "Cultural and Historical Assets". Codes and keys already
  issued keep working. The PDF in that section (CUA - AR+ID - VOL VA) still says "Cultural Assets" on its own pages.

What stays as it is
- The footer (Privacy policy, Ethical framework, Sustainability framework), every animation and transition, the stylesheet,
  every other page's content.
"""
os.makedirs(dest, exist_ok=True); z = os.path.join(dest, NAME + '.zip')
if os.path.exists(z): os.remove(z)
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
    zf.writestr(NAME + '/README-HOST.txt', README.replace('\n', '\r\n'))
    zf.writestr(NAME + '/1 STUDIO - read first.txt', STUDIO.replace('\n', '\r\n'))
    zf.writestr(NAME + '/DELETE.txt', open(os.path.join(out, 'DELETE.txt'), 'rb').read())
    zf.writestr(NAME + '/indexnow-urls.txt', open(os.path.join(out, 'indexnow-urls.txt'), 'rb').read())
    for f in files: zf.write(os.path.join(up, f), NAME + '/upload/' + f)
    for f in sorted([f for f in files if f not in new and f != 'api/resources.php'] + dele): zf.write(os.path.join(base, f), NAME + '/undo/' + f)
    for f in PRIV: zf.write(os.path.join(priv, f), NAME + '/private/' + f)
with zipfile.ZipFile(z) as zf:
    assert zf.testzip() is None
    print(len(zf.namelist()), 'entries', os.path.getsize(z), 'bytes ->', z)
