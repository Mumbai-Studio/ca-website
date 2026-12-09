#!/usr/bin/env python3
"""A small follow-up patch: only the files that differ from the patch before it. The host's note comes from a text file
with the placeholders {FILES} and {N}. Usage: pack_small.py <new out dir> <previous out dir> <name> <note file> [private docs folder to send whole]"""
import sys, os, hashlib, zipfile, filecmp
new, old, NAME, note = sys.argv[1:5]; PD = sys.argv[5] if len(sys.argv) > 5 else ''; nu, ou = os.path.join(new, 'upload'), os.path.join(old, 'upload')
walk = lambda b: sorted(os.path.relpath(os.path.join(r, f), b).replace(os.sep, '/') for r, _, fs in os.walk(b) for f in fs)
N, O = walk(nu), set(walk(ou))
ch = [f for f in N if f not in O or not filecmp.cmp(os.path.join(nu, f), os.path.join(ou, f), shallow=False)]
gone = sorted(f for f in O if f not in set(N) and f.startswith('assets/'))
# keep any old asset still named by a file the site will serve after this patch (new files, or old files not replaced)
_txt = lambda p: open(p, encoding='utf-8', errors='replace').read() if p.endswith(('.html', '.js', '.css', '.json', '.txt', '.xml')) else ''
_live = ''.join(_txt(os.path.join(nu, f)) for f in N) + ''.join(_txt(os.path.join(ou, f)) for f in O if f not in set(N) and f not in gone)
gone = [g for g in gone if os.path.basename(g) not in _live]
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
for f in ch:
    if f.endswith(('.html', '.js', '.css', '.md', '.txt')):
        t = open(os.path.join(nu, f), encoding='utf-8', errors='replace').read()
        for bad in ['MumbaiStudio', 'test-pass']: assert bad not in t, (f, bad)
PF = walk(PD) if PD else []
rows = '\n'.join(f'  {f}\n      {os.path.getsize(os.path.join(nu, f))}  {sha(os.path.join(nu, f))}' for f in ch)
prow = '\n'.join(f'  _private/resources/docs/{f}\n      {os.path.getsize(os.path.join(PD, f))}  {sha(os.path.join(PD, f))}' for f in PF)
readme = open(note, encoding='utf-8').read().replace('{FILES}', rows).replace('{N}', str(len(ch))).replace('{PFILES}', prow).replace('{PN}', str(len(PF)))
open(os.path.join(new, 'README-HOST.txt'), 'w', encoding='utf-8', newline='\r\n').write(readme)
open(os.path.join(new, 'DELETE.txt'), 'w', encoding='utf-8').write(''.join(g + '\n' for g in gone))
z = os.path.join(new, NAME + '.zip')
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
    for n in ['README-HOST.txt', 'DELETE.txt']: zf.write(os.path.join(new, n), NAME + '/' + n)
    for f in ch: zf.write(os.path.join(nu, f), NAME + '/upload/' + f)
    for f in PF: zf.write(os.path.join(PD, f), NAME + '/private/_private/resources/docs/' + f, zipfile.ZIP_STORED if f.endswith(('.jpg', '.pdf')) else zipfile.ZIP_DEFLATED)
print(len(ch), 'files +', len(PF), 'private files', os.path.getsize(z) // 1024, 'KB'); print('\n'.join(ch)); print('DELETE', gone)
