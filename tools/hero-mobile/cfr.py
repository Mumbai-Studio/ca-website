import sys, os, json
d = sys.argv[1]; fps = 50
times = json.load(open(os.path.join(d, 'times.json'))); t0 = times[0]
td = os.path.join(d, 'ticks'); os.makedirs(td, exist_ok=True)
j = 0; n = int((times[-1] - t0) * fps) + 1
for k in range(n):
    t = t0 + k / fps
    while j + 1 < len(times) and times[j + 1] <= t: j += 1
    dst = os.path.join(td, 't%05d.jpg' % k)
    if os.path.lexists(dst): os.remove(dst)
    os.symlink(os.path.abspath(os.path.join(d, 'f%05d.jpg' % j)), dst)
print(d, n, 'ticks')
