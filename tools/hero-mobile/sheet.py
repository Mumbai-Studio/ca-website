import sys, os, json, glob
from PIL import Image, ImageDraw
d, out, label = sys.argv[1], sys.argv[2], sys.argv[3]
cl = json.load(open(os.path.join(d, 'classes.json'))); hp = next(t for t, c in cl if 'hp2' in c)
L = open(os.path.join(d, 'list.txt')).read().split('\n'); fr = []; 
import re
# rebuild frame times from durations
t = None; files = [l[6:-1] for l in L if l.startswith('file')]; durs = [float(l.split()[1]) for l in L if l.startswith('duration')]
# absolute times: stored in names order; recover from metadata via a side file if present
meta = json.load(open(os.path.join(d, 'times.json')))
pick = []
for k in range(14):
    want = hp - 0.2 + k * 0.2
    i = min(range(len(meta)), key=lambda j: abs(meta[j] - want)); pick.append((round(meta[i] - hp, 2), files[i]))
ims = []
for dt, f in pick:
    im = Image.open(f); w, h = im.size; im = im.crop((0, int(h * .45), w, int(h * .97))).resize((w // 3, int(h * .52) // 3))
    ImageDraw.Draw(im).text((6, 4), '%+.1fs' % dt, fill=(255, 220, 0)); ims.append(im)
W, H = ims[0].size; sh = Image.new('RGB', (W * 7 + 6 * 4, H * 2 + 4 + 18), 'white'); ImageDraw.Draw(sh).text((4, 2), label, fill=(0, 0, 0))
for i, im in enumerate(ims): sh.paste(im, ((i % 7) * (W + 4), 18 + (i // 7) * (H + 4)))
sh.save(out)
