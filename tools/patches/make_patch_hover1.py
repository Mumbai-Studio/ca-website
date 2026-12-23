#!/usr/bin/env python3
"""Live patch 2026-12-23-hover1, on top of 2026-12-23-sectors2 (live on 23 December 2026).

The picture that follows the mouse over the titles (Expertise and sector lists, Work index) was switched on once, at load, only if the
browser called its MAIN pointer a mouse. A Surface used as a tablet, or with its keyboard folded back, reports touch only
(hover: none, pointer: coarse, any-pointer: coarse) although mouse events arrive, so the picture never came. Now each pointer
decides for itself: a mouse or trackpad (or pen) shows the picture on every device, a finger never does.
Also: Escape hides the picture on published pages too (the prerendered page carries data-esc="1", which stopped the listener).
Nothing else changes: same picture, size, place, fade and style sheet.
Usage: make_patch_hover1.py <full site of sectors2> <out dir>"""
import sys, os, hashlib, shutil
base, out = sys.argv[1:3]; full = os.path.join(out, 'full')
shutil.rmtree(out, ignore_errors=True); shutil.copytree(base, full)
rd = lambda p: open(os.path.join(full, p), encoding='utf-8', newline='').read()
def wr(p, t): open(os.path.join(full, p), 'w', encoding='utf-8', newline='').write(t)
h12 = lambda t: hashlib.sha256(t.encode()).hexdigest()[:12]
def sub(t, a, b):
    assert t.count(a) == 1, (t.count(a), a[:90]); return t.replace(a, b)
def asset(k):
    f = [x for x in os.listdir(os.path.join(full, 'assets')) if x.startswith(k + '.') and x.endswith('.js')]; assert len(f) == 1, f; return 'assets/' + f[0]
O7, OL = asset('site-7'), asset('load')
s = rd(O7)
s = sub(s, 'function Ta(e=".xi",t){if(!wa)return;const a=v("#cimg");a.dataset.esc||(a.dataset.esc="1",document.addEventListener(',
           'let cimgEsc=0,cimgOn=null;function Ta(e=".xi",t){const a=v("#cimg");cimgEsc||(cimgEsc=1,a.dataset.esc="1",document.addEventListener(')
s = sub(s, 's.addEventListener("mouseenter",o=>{const n=s.dataset.img.startsWith("bands:")',
           's.addEventListener("pointerenter",o=>{if(o.pointerType==="touch")return;wa||(cimgOn=s,Ns());const n=s.dataset.img.startsWith("bands:")')
s = sub(s, 's.addEventListener("mouseleave",()=>a.classList.remove("on")),s.addEventListener("mousemove",i)})}',
           's.addEventListener("pointerleave",()=>{a.classList.remove("on"),cimgOn&&(cimgOn=null,Ns())}),s.addEventListener("pointermove",o=>{o.pointerType==="touch"||i(o)})})}')
# one title in crimson at a time: on a touch-first device the title nearest the middle is crimson while scrolling; the mouse's title takes over
s = sub(s, 'for(const o of e)o.classList.toggle("xon",o===s)}', 'cimgOn&&cimgOn.isConnected&&(s=cimgOn);for(const o of e)o.classList.toggle("xon",o===s)}')
N7 = f'assets/site-7.{h12(s)}.js'; wr(N7, s); os.remove(os.path.join(full, O7))
l = sub(rd(OL), '/' + O7, '/' + N7); NL = f'assets/load.{h12(l)}.js'; wr(NL, l); os.remove(os.path.join(full, OL))
n = 0
for d, _, fs in os.walk(full):
    for f in fs:
        if f.endswith('.html'):
            p = os.path.relpath(os.path.join(d, f), full); t = rd(p)
            if '/' + OL in t: wr(p, sub(t, '/' + OL, '/' + NL)); n += 1
wr('version.txt', 'Collaborative Architecture website\nversion 2026-12-23-hover1\npatch on top of 2026-12-23-sectors2 (the picture that follows the mouse over the titles works on touch laptops too; Escape hides it)\n')
print(O7, '->', N7, '|', OL, '->', NL, '|', n, 'pages')
