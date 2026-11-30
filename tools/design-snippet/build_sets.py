#!/usr/bin/env python3
"""Design Snippet in four rotating sets (draft, 29 November 2026). One page and one 12-page A4 PDF per set, with the structure,
layout and print styles of the live page (build_page.py, which this script runs with another set of exercises and a slight
change of colour). Set 1 is the live set with The Sheet in place of The Screen.
Usage: build_sets.py <sets.txt> <out dir>          drafts that stand on their own (fonts and logo inside each file)
       build_sets.py <sets.txt> <out dir> site     the files for the site (30 November 2026): design-snippet/index.html and its PDF
                                                   are Set 1; design-snippet/sets/ holds Sets 2 to 4, which the server shows in
                                                   their quarter at the same two addresses (tools/patches/make_patch_rotate1.py)
Needs Chrome for the PDFs."""
import sys, os, re, math, random, base64, subprocess, html

HERE = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(HERE, '..', '..', 'public')
SRC = open(os.path.join(HERE, 'build_page.py'), encoding='utf-8').read()
SETS_TXT, OUT = sys.argv[1], sys.argv[2]
SITE_MODE = len(sys.argv) > 3 and sys.argv[3] == 'site'

# ============================== drawings of the new exercises (generated, schematic, "one way of many") ==============================
def svg(cls, w, h, body, label):
    return f'<svg class="dg nx {cls}" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">{body}</svg>'
def T(x, y, s, c='', a=''):
    return f'<text x="{x:.1f}" y="{y:.1f}"{f" class={chr(34)}{c}{chr(34)}" if c else ""}{f" text-anchor={chr(34)}{a}{chr(34)}" if a else ""}>{s}</text>'
def notes(x, y, lines, step=11):
    return ''.join(T(x, y + i * step, l, 'b' if i == 0 else '') for i, l in enumerate(lines))
def L(x1, y1, x2, y2, c='n-l'):
    return f'<line class="{c}" x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}"/>'
def R(x, y, w, h, c='n-w'):
    return f'<rect class="{c}" x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}"/>'
def hdim(x1, x2, y, label):
    return L(x1, y, x2, y, 'n-d') + L(x1, y - 3, x1, y + 3, 'n-d') + L(x2, y - 3, x2, y + 3, 'n-d') + T((x1 + x2) / 2, y + 10, label, '', 'middle')
def vdim(x, y1, y2, label):
    return L(x, y1, x, y2, 'n-d') + L(x - 3, y1, x + 3, y1, 'n-d') + L(x - 3, y2, x + 3, y2, 'n-d') + T(x + 6, (y1 + y2) / 2 + 2, label)

def sheet_svg():
    s, ox, oy = .1, 4, 6
    cuts = [(0, 1220, 1220, 1220), (0, 610, 1220, 610), (0, 1830, 1220, 1830), (610, 0, 610, 610), (400, 610, 400, 1220), (800, 610, 800, 1220),
            (610, 1220, 610, 1830), (610, 1525, 1220, 1525), (400, 1830, 400, 2440), (800, 1830, 800, 2440)]
    b = R(ox, oy, 122, 244, 'n-y')
    for i, (x1, y1, x2, y2) in enumerate(cuts):
        b += L(ox + x1 * s, oy + y1 * s, ox + x2 * s, oy + y2 * s, 'n-l')
    for i, (x1, y1, x2, y2) in enumerate(cuts):
        mx, my = ox + (x1 + x2) / 2 * s, oy + (y1 + y2) / 2 * s
        b += f'<circle class="n-r" cx="{mx:.1f}" cy="{my:.1f}" r="5.4"/>' + T(mx, my + 2.3, f'{i+1}', 'w', 'middle')
    b += hdim(ox, ox + 122, oy + 252, '1220') + vdim(ox + 130, oy, oy + 244, '2440')
    b += notes(170, 200, ['10 straight cuts', '11 pieces', 'no offcuts', 'one way of many'])
    return svg('tallp', 250, 276, b, 'A plywood sheet 1220 by 2440 mm divided by ten numbered straight cuts into eleven pieces, with nothing left over. One way of many.')

def bricks_svg():
    w, h, ox, oy = 17.25, 5.6, 2, 6
    b = ''.join(R(ox + i * w + .4, oy + j * h + .4, w - .8, h - .8, 'n-g') for j in range(8) for i in range(15))
    b += hdim(ox, ox + 15 * w, oy + 8 * h + 8, '15 &#215; 8 = 120 bricks')
    b += R(ox, oy + 76, 46, 15, 'n-y') + T(ox + 54, oy + 82, 'one brick', 'b') + T(ox + 54, oy + 92, '230 &#215; 110 &#215; 75 mm')
    return svg('', 270, 106, b, 'The kit: 120 bricks, each 230 by 110 by 75 mm, drawn as a stack fifteen wide and eight high.')

def shadow_svg():
    m, ox, oy = 50, 12, 10                      # 50 units to the metre; ground 3 x 3 m
    ex, ey, k = .990, .139, 1 / math.tan(math.radians(30))   # 16:00, 21 March, 19 N: sun in the west at about 30 degrees; shadows run east
    P = lambda x, y: (ox + x * m, oy + (3 - y) * m)
    c = [(.75, .75), (2.25, .75), (2.25, 2.25), (.75, 2.25)]
    segs = []
    for i in range(4):
        a, bb = c[i], c[(i + 1) % 4]; n = 3 if i == 0 else 2
        for j in range(n): segs.append(((a[0] + (bb[0] - a[0]) * j / n, a[1] + (bb[1] - a[1]) * j / n), (a[0] + (bb[0] - a[0]) * (j + 1) / n, a[1] + (bb[1] - a[1]) * (j + 1) / n)))
    b = R(ox, oy, 150, 150, 'n-w')
    rods = ''
    for B, S in segs:
        vx, vy = S[0] - B[0], S[1] - B[1]; ve = vx * ex + vy * ey
        A_, B_, C_ = k * k + 1, -2 * k * ve, vx * vx + vy * vy - 1
        h = (-B_ + math.sqrt(B_ * B_ - 4 * A_ * C_)) / (2 * A_)       # the height of the rod's top (rod 1 m long)
        px, py = vx - k * h * ex, vy - k * h * ey                      # the rod in plan
        b += L(*P(*B), *P(*S), 'n-sh')
        rods += L(*P(*B), *P(B[0] + px, B[1] + py), 'n-k') + f'<circle class="n-dot" cx="{P(*B)[0]:.1f}" cy="{P(*B)[1]:.1f}" r="1.9"/><circle class="n-o" cx="{P(B[0]+px, B[1]+py)[0]:.1f}" cy="{P(B[0]+px, B[1]+py)[1]:.1f}" r="1.6"/>'
    b += rods + hdim(ox, ox + 150, oy + 158, '3000')
    b += L(ox + 2, oy + 14, ox + 30, oy + 18, 'n-rl') + T(ox + 4, oy + 10, 'sun, 16:00', 'r')
    b += notes(176, 96, ['9 rods of 1000', 'dot: foot of a rod', 'ring: its top, in plan', 'grey: its shadow', 'one way of many'])
    b += L(190, 30, 190, 12, 'n-l') + T(190, 9, 'N', 'b', 'middle')
    return svg('', 290, 182, b, 'Plan of a ground 3 by 3 m with nine leaning rods whose shadows at 16:00 join into one closed square. One way of many.')

def loop_svg():
    r, b = 24, ''
    for j in range(2):
        for i in range(12):
            x, y = 4 + i * 30, 6 + j * 34
            b += f'<path class="n-arc" d="M{x} {y+r} A{r} {r} 0 0 1 {x+r} {y}"/>'
    b += ''.join(f'<circle class="n-dot" cx="{5 + i * 7.45:.1f}" cy="80" r="1.5"/>' for i in range(48))
    b += notes(372, 20, ['24 arcs', 'radius 600', '100 &#215; 18 mm']) + T(372, 83, '48 bolts', 'b')
    return svg('', 440, 92, b, 'The kit: 24 identical plywood quarter-circle arcs of 600 mm radius, and 48 bolts.')

def library_svg():
    rnd = random.Random(7); s, ox, oy = .1, 4, 6
    rows = [450, 400, 340, 300, 260, 230]
    b = R(ox, oy, 360, 240, 'n-w'); y = 2400; count = 0; board = 0
    for rh in rows:
        y -= 18; b += L(ox, oy + y * s, ox + 360, oy + y * s, 'n-bd'); board += 3600
        x = 0
        while x < 3600 - 1:
            w = min(rnd.choice([420, 520, 600, 700, 780]), 3600 - x)
            if 3600 - x - w < 300: w = 3600 - x
            bx = x + 14
            while bx < x + w - 70 and count < 240 and rnd.random() > .04:
                t = rnd.randint(10, 58); bh = rnd.randint(rh - 110, rh - 32)
                b += R(ox + bx * s, oy + (y - bh) * s, t * s - .25, bh * s, rnd.choice(['n-g', 'n-g', 'n-c', 'n-y', 'n-rr'])); bx += t + 2; count += 1
            x += w
            if x < 3600: b += L(ox + x * s, oy + y * s, ox + x * s, oy + (y - rh) * s, 'n-bd'); board += rh
        y -= rh
    b += L(ox, oy + (y - 18) * s, ox + 360, oy + (y - 18) * s, 'n-bd'); board += 3600
    assert count == 240, count
    b += hdim(ox, ox + 360, oy + 248, '3600') + vdim(ox + 368, oy, oy + 240, '2400')
    b += notes(400, 150, ['240 books', f'{board/1000:.0f} m of board', '6 shelves', 'one way of many'])
    return svg('', 470, 266, b, 'Elevation of a wall of shelves 3600 by 2400 mm holding 240 books of different heights and thicknesses. One way of many.')

def bridge_svg():
    s, ox, oy, d = .055, 30, 30, 900
    X = lambda x: ox + x * s
    b = ''
    for x in range(250, 6000, 500): b += L(X(x), oy - 16, X(x), oy - 6, 'n-d')
    b += T(X(3000), oy - 20, '3 kN/m&#178;', '', 'middle')
    top = [500 + 1000 * i for i in range(6)]; bot = [1000 * i for i in range(7)]
    for i, t in enumerate(top): b += L(X(bot[i]), oy + d * s, X(t), oy, 'n-k2') + L(X(t), oy, X(bot[i + 1]), oy + d * s, 'n-k2')
    for i in range(5): b += L(X(top[i]), oy, X(top[i + 1]), oy, 'n-k2')
    b += L(X(0), oy + d * s, X(6000), oy + d * s, 'n-deck')
    for x in (0, 6000): b += f'<path class="n-g" d="M{X(x):.1f} {oy+d*s+2:.1f} l-7 11 h14z"/>'
    b += hdim(X(0), X(6000), oy + d * s + 22, '6000 clear')
    b += L(X(0), 128, X(2400), 128, 'n-k2') + T(X(2400) + 8, 130, 'one stock length: 45 &#215; 95 &#215; 2400, no more than 60', '')
    b += notes(378, 34, ['deflection', 'under 24 mm', 'one way of many'])
    return svg('', 450, 136, b, 'Elevation of a footbridge spanning 6 m, a truss of short timber members bolted together, with one 2400 mm stock length drawn to scale.')

def ceiling_svg():
    m, ox, oy = 17, 4, 6
    src = [(0, 6, 1.0), (15.5, 0, .8), (9, 12, 1.2)]            # stage on the left wall, door at the bottom, noisy wall along the top
    b = R(ox, oy, 18 * m, 12 * m, 'n-w')
    for j in range(20):
        for i in range(30):
            x, y = (i + .5) * .6, (j + .5) * .6
            v = max(w_ * math.exp(-(math.hypot(x - sx, (y - sy) * (1 if sy != 12 else 2.2)) / 5.2) ** 2) for sx, sy, w_ in src)
            t = min(9, int(v * 9.99 / 1.2))
            b += f'<line class="n-bf" style="stroke-width:{.35 + t * .33:.2f}" x1="{ox + (x - .24) * m:.1f}" y1="{oy + (12 - y) * m:.1f}" x2="{ox + (x + .24) * m:.1f}" y2="{oy + (12 - y) * m:.1f}"/>'
    b += R(ox - 1.5, oy + 4.6 * m, 4, 2.8 * m, 'n-r') + R(ox + 14.8 * m, oy + 12 * m - 2.5, 1.4 * m, 4, 'n-r') + R(ox + 3 * m, oy - 1.5, 12 * m, 3, 'n-r')
    b += hdim(ox, ox + 18 * m, oy + 12 * m + 9, '18 000') + vdim(ox + 18 * m + 7, oy, oy + 12 * m, '12 000')
    nx = ox + 18 * m + 36
    b += notes(nx, 30, ['600 baffles', '10 depths', 'on a 600 grid']) + T(nx, 78, 'red: the stage,', 'r') + T(nx, 89, 'the door and', 'r') + T(nx, 100, 'the noisy wall', 'r')
    for t in (0, 4, 9): b += f'<line class="n-bf" style="stroke-width:{.35 + t * .33:.2f}" x1="{nx}" y1="{128 + t * 3.4:.1f}" x2="{nx + 10}" y2="{128 + t * 3.4:.1f}"/>' + T(nx + 15, 130 + t * 3.4, ['100 deep', '', '', '', '320', '', '', '', '', '600 deep'][t])
    b += T(nx, 190, 'one way of many')
    return svg('', 452, 232, b, 'Ceiling plan of a room 18 by 12 m with 600 baffles on a 600 mm grid, deepest near the stage, the door and the noisy wall. One way of many.')

def cards_svg():
    b, c = '', 16
    def card(x, y, c, k):
        t = R(x, y, c, c, 'n-y')
        for ax, ay, dx, dy in [(.5, 0, 0, 1), (.5, 1, 0, -1), (0, .5, 1, 0), (1, .5, -1, 0)]:
            t += L(x + ax * c, y + ay * c, x + ax * c + dx * c * .25, y + ay * c + dy * c * .25, k)
        return t
    for j in range(4):
        for i in range(10): b += card(3 + i * 20, 6 + j * 20, c, 'n-l')
    b += T(3, 96, '40 cards', 'b')
    b += card(216, 8, 60, 'n-k2') + hdim(216, 276, 76, '400') + T(248, 30, 'slot 100', '') + T(216, 96, '9 mm thick')
    return svg('', 300, 102, b, 'The kit: 40 square plywood cards of 400 mm, each with a slot 100 mm deep at the middle of every edge.')

def weave_svg():
    u, ox, oy, b = 5, 4, 6, ''
    b += R(ox, oy, 24 * u, 48 * u, 'n-w')
    for j in range(48):
        for i in range(24):
            if (i + 2 * j + j // 8) % 5 < 2: b += R(ox + i * u, oy + j * u, u, u, 'n-g')
    for i in range(1, 24): b += L(ox + i * u, oy, ox + i * u, oy + 48 * u, 'n-h')
    for j in range(1, 48): b += L(ox, oy + j * u, ox + 24 * u, oy + j * u, 'n-h')
    b += hdim(ox, ox + 120, oy + 248, '1200') + vdim(ox + 127, oy, oy + 240, '2400')
    b += notes(166, 170, ['24 &#215; 48 strips', 'black: horizontal over', 'over two, under three,', 'shifted two each row', 'one way of many'])
    return svg('tallp', 262, 268, b, 'Weave diagram of a screen 1200 by 2400 mm: a grid of black and white squares showing where each horizontal strip passes over. One way of many.')

def lattice_svg():
    s, b, x = .06, '', 4
    for Lmm in (900, 1500, 2100):
        for k in range(12): b += L(x, 8 + k * 4.4, x + Lmm * s, 8 + k * 4.4, 'n-k2')
        b += T(x, 74, f'12 &#215; {Lmm}', 'b'); x += Lmm * s + 26
    b += notes(372, 16, ['36 beams', '60 &#215; 60 mm']) + hdim(372, 372 + 1000 * s, 56, '1000')
    return svg('', 444, 82, b, 'The kit: 36 timber beams of 60 by 60 mm, twelve each of 900, 1500 and 2100 mm, drawn to scale.')

def ramp_svg():
    m, ox, oy = 16, 6, 6
    P = lambda x, y: (ox + x * m, oy + (12 - y) * m)
    pts = [(.75, .75), (11.25, .75), (11.25, 4.5), (.75, 4.5), (.75, 8.25), (11.25, 8.25), (11.25, 11.25)]
    pl = ' '.join(f'{P(*p)[0]:.1f},{P(*p)[1]:.1f}' for p in pts)
    b = R(ox, oy, 192, 192, 'n-w') + f'<polyline class="n-band" points="{pl}"/>'
    for p in pts[1:-1]: b += R(P(*p)[0] - 12, P(*p)[1] - 12, 24, 24, 'n-y')
    b += f'<polyline class="n-l" style="fill:none" points="{pl}"/>'
    for tx, ty in [(4, 2.65), (8, 6.4), (3.2, 10.3)]:
        x, y = P(tx, ty); b += f'<circle class="n-tree" cx="{x:.1f}" cy="{y:.1f}" r="13"/><circle class="n-r" cx="{x:.1f}" cy="{y:.1f}" r="2.6"/>'
    b += f'<circle class="n-dot" cx="{P(*pts[0])[0]}" cy="{P(*pts[0])[1]}" r="3"/><circle class="n-dot" cx="{P(*pts[-1])[0]}" cy="{P(*pts[-1])[1]}" r="3"/>'
    b += T(P(*pts[0])[0] + 6, P(*pts[0])[1] - 15, '&#177;0', 'b') + T(P(*pts[-1])[0] - 8, P(*pts[-1])[1] + 4, '+3000', 'b', 'end')
    b += hdim(ox, ox + 192, oy + 200, '12 000')
    b += notes(222, 110, ['42 m of ramp at 1:12', '5 landings', '1500 wide', 'three trees, each', 'with 1000 clear', 'one way of many'])
    return svg('', 380, 218, b, 'Plan of a plot 12 by 12 m with a ramp 1500 mm wide that rises 3 m in three long runs, with landings at the turns, around three trees. One way of many.')

def hull_svg():
    b = R(4, 8, 216, 108, 'n-y')
    for k in range(1, 12):
        pts = ' '.join(f'{4 + k * 18 + 6 * math.sin(y / 108 * math.pi + k * .55):.1f},{8 + y}' for y in range(0, 109, 6))
        b += f'<polyline class="n-l" style="fill:none" points="{pts}"/>'
    b += hdim(4, 220, 124, '6000') + vdim(227, 8, 116, '3000')
    top = [(260 + t * 150, 44 - 16 * math.sin(t * math.pi) - 6 * t) for t in [i / 24 for i in range(25)]]
    bot = [(260 + t * 150, 70 - 9 * math.sin(t * math.pi) - 2 * t) for t in [i / 24 for i in range(25)]]
    b += '<path class="n-w" d="M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in top + bot[::-1]) + 'Z"/>'
    for x, y in top[1:-1]: b += f'<circle class="n-dot" cx="{x:.1f}" cy="{y+2.6:.1f}" r=".9"/>'
    for x, y in bot[1:-1]: b += f'<circle class="n-dot" cx="{x:.1f}" cy="{y-2.6:.1f}" r=".9"/>'
    b += T(335, 54, 'S07', 'b', 'middle') + notes(260, 96, ['strip 07 of 12, unrolled', 'stitching holes every 150', 'one way of many'])
    return svg('', 440, 138, b, 'Plan of a curved surface 6 by 3 m divided into twelve strips, and one strip unrolled flat with its stitching holes. One way of many.')

def mix_svg():
    bw, fh, ox, oy = 12, 8, 6, 8
    comps = [[4, 3, 3], [2, 2, 3, 3], [3, 4, 3], [4, 2, 2, 2], [3, 3, 4], [2, 3, 3, 2], [4, 4, 2], [3, 2, 2, 3], [2, 4, 4], [3, 3, 2, 2], [4, 2, 4], [2, 2, 2, 4]]
    b, n = '', {2: 0, 3: 0, 4: 0}
    for f in range(24):
        x = 0
        for w in comps[f % 12] if f < 12 else comps[(f * 5 + 3) % 12]:
            b += R(ox + x * bw, oy + (23 - f) * fh, w * bw, fh, {2: 'n-w', 3: 'n-c', 4: 'n-y'}[w]); x += w; n[w] += 1
    tot = sum(n.values())
    b += hdim(ox, ox + 120, oy + 200, '30 000, 10 bays') + vdim(ox + 127, oy, oy + 192, '24 floors')
    nx = 190
    b += T(nx, 24, 'west face, to the sea', 'b')
    for i, (w, c) in enumerate([(2, 'n-w'), (3, 'n-c'), (4, 'n-y')]):
        b += R(nx, 38 + i * 16, w * 8, 9, c) + T(nx + 40, 46 + i * 16, f'{["two", "three", "four"][i]} bays &#183; {n[w]} &#183; {n[w]*100/tot:.0f}%')
    b += notes(nx, 108, ['on this face alone', 'the whole tower:', '40 / 40 / 20', 'one way of many'])
    return svg('', 380, 220, b, 'West elevation of a 24-floor tower, ten bays wide, each floor divided into apartments two, three or four bays wide, no two floors above one another alike. One way of many.')

def fabric_svg():
    s = 25
    b = R(3, 8, 6 * s, 3 * s, 'n-y') + hdim(3, 3 + 6 * s, 3 * s + 16, '6000') + vdim(6 * s + 10, 8, 8 + 3 * s, '3000')
    for i in range(6): b += L(196 + i * 9, 8 + 3 * s, 196 + i * 9, 8 + 3 * s - 2.4 * s, 'n-k2')
    b += T(196, 3 * s + 20, '6 poles of 2400', 'b')
    for i in range(12): b += f'<path class="n-g" d="M{4 + i * 9} 110 l3 -9 l3 9z"/>'
    b += T(116, 110, '12 pegs', 'b') + T(196, 110, 'rope, as needed')
    return svg('', 290, 116, b, 'The kit: one piece of fabric 3 by 6 m, six poles of 2400 mm and twelve pegs, drawn to scale.')

def tile_svg():
    Tp = [(0, 0), (.3, 0), (.42, -.2), (.62, -.2), (.5, 0), (1, 0)]; Lp = [(0, 0), (0, .3), (.2, .42), (.2, .62), (0, .5), (0, 1)]
    poly = Tp + [(1 + x, y) for x, y in Lp[1:]] + [(x, 1 + y) for x, y in Tp[::-1][1:]] + [(x, y) for x, y in Lp[::-1][1:-1]]
    def tile(x0, y0, u, c): return f'<path class="{c}" d="M' + ' L'.join(f'{x0 + x * u:.2f} {y0 + y * u:.2f}' for x, y in poly) + 'Z"/>'
    u, ox, oy = 15, 4, 6
    b = f'<clipPath id="tf"><rect x="{ox}" y="{oy}" width="150" height="150"/></clipPath><g clip-path="url(#tf)">'
    for j in range(-1, 11):
        for i in range(-1, 11): b += tile(ox + i * u, oy + j * u, u, 'n-y' if (i + j) % 2 else 'n-w')
    b += '</g>' + f'<rect class="n-fr" x="{ox}" y="{oy}" width="150" height="150"/>' + hdim(ox, ox + 150, oy + 158, '3000')
    b += tile(186, 22, 48, 'n-y') + hdim(186, 234, 86, '300') + notes(178, 116, ['one tile, repeated', 'never mirrored', 'cut at the walls', 'one way of many'])
    return svg('', 280, 180, b, 'A floor 3 by 3 m covered without gaps by one interlocking tile shape in two colors, and the single tile drawn larger. One way of many.')

def hinge_svg():
    a, b = 30, ''; h = a * .866
    for k in range(12):
        x = 4 + k * 19
        b += f'<path class="n-y" d="M{x} {8+h:.1f} L{x+a} {8+h:.1f} L{x+a/2} 8Z"/>' if k % 2 == 0 else f'<path class="n-y" d="M{x} 8 L{x+a} 8 L{x+a/2} {8+h:.1f}Z"/>'
    b += hdim(4, 34, 46, '1200') + T(60, 56, '12 panels, 12 mm thick', 'b')
    for i in range(18): b += R(266 + (i % 9) * 13, 10 + (i // 9) * 12, 9, 2.2, 'n-r') + R(266 + (i % 9) * 13, 13.2 + (i // 9) * 12, 9, 2.2, 'n-r')
    b += T(266, 56, '18 hinges, a full edge each', 'b')
    return svg('', 440, 64, b, 'The kit: twelve equilateral triangular plywood panels with sides of 1200 mm, and eighteen hinges.')

def columns_svg():
    rnd = random.Random(11); m, ox, oy = 9, 4, 6
    P = lambda x, y: (ox + x * m, oy + (20 - y) * m)
    doors = [(0, 6.5), (19, 20), (24.5, 0)]
    def dseg(p, a, b_):
        vx, vy = b_[0] - a[0], b_[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / (vx * vx + vy * vy)))
        return math.hypot(p[0] - a[0] - t * vx, p[1] - a[1] - t * vy)
    pairs = [(doors[0], doors[1]), (doors[1], doors[2]), (doors[0], doors[2])]
    dp = lambda p: min(dseg(p, a, b_) for a, b_ in pairs)
    cols, tries = [], 0
    while len(cols) < 40 and tries < 200000:
        tries += 1; p = (rnd.uniform(.8, 29.2), rnd.uniform(.8, 19.2)); d = dp(p)
        if d < 1.2 + .25: continue
        sp = max(1.6, 4.4 - .5 * (d - 1.4))
        if all(math.hypot(p[0] - q[0], p[1] - q[1]) >= min(sp, max(1.6, 4.4 - .5 * (dp(q) - 1.4))) for q in cols): cols.append(p)
    assert len(cols) == 40
    b = R(ox, oy, 270, 180, 'n-w')
    for a, b_ in pairs: b += f'<line class="n-path" x1="{P(*a)[0]:.1f}" y1="{P(*a)[1]:.1f}" x2="{P(*b_)[0]:.1f}" y2="{P(*b_)[1]:.1f}"/>'
    b = f'<clipPath id="hc"><rect x="{ox}" y="{oy}" width="270" height="180"/></clipPath>' + R(ox, oy, 270, 180, 'n-w') + '<g clip-path="url(#hc)">' + ''.join(f'<line class="n-path" x1="{P(*a)[0]:.1f}" y1="{P(*a)[1]:.1f}" x2="{P(*b_)[0]:.1f}" y2="{P(*b_)[1]:.1f}"/>' for a, b_ in pairs) + '</g>' + f'<rect class="n-fr" x="{ox}" y="{oy}" width="270" height="180"/>'
    for x, y in cols: b += f'<circle class="n-dot" cx="{P(x, y)[0]:.1f}" cy="{P(x, y)[1]:.1f}" r="2.3"/>'
    for i, (x, y) in enumerate(doors):
        X, Y = P(x, y); b += (R(X - 2, Y - 11, 4, 22, 'n-r') if x == 0 else R(X - 11, Y - 2, 22, 4, 'n-r'))
    b += hdim(ox, ox + 270, oy + 188, '30 000') + vdim(ox + 277, oy, oy + 180, '20 000')
    b += notes(322, 110, ['40 columns', 'three doors (red)', 'paths 2400 clear', 'one way of many'])
    return svg('', 420, 208, b, 'Plan of a hall 30 by 20 m with three doors, a clear straight path between every pair of doors, and forty columns standing closest together away from the paths. One way of many.')

def offcuts_svg():
    rnd = random.Random(5); s = .022
    recs = sorted([(rnd.randint(200, 900), rnd.randint(300, 1200)) for _ in range(80)], key=lambda r: -r[1])
    b, x, y, rowh = '', 4, 6, 0
    for i, (w, h) in enumerate(recs):
        if x + w * s > 292: x, y, rowh = 4, y + rowh + 3, 0
        b += R(x, y, w * s, h * s, 'n-y' if i % 7 == 3 else 'n-w'); x += w * s + 2.4; rowh = max(rowh, h * s)
    H = y + rowh
    area = sum(w * h for w, h in recs) / 1e6
    b += T(4, H + 13, f'80 offcuts, 18 mm, {area:.0f} m&#178; in all', 'b')
    b += R(304, 6, 6000 * s, 2400 * s, 'n-fr2') + hdim(304, 304 + 6000 * s, 6 + 2400 * s + 8, '6000') + T(304 + 3000 * s, 6 + 1200 * s + 2, 'the wall', 'b', 'middle') + T(304, 92, '2400 high, 14.4 m&#178; a face')
    return svg('', 444, max(H + 20, 100), b, 'The inventory: eighty rectangular plywood offcuts of different sizes drawn to scale, beside the outline of the wall of 6000 by 2400 mm to be built from them.')

def sequence_svg():
    c, ox, oy, n = 21, 6, 6, 8
    mem = []
    for j in range(n + 1):
        for i in range(n): mem.append(((i, j), (i + 1, j))); mem.append(((j, i), (j, i + 1)))
    for j in range(n):
        for i in range(n): mem.append(((i, j), (i + 1, j + 1)) if (i + j) % 2 == 0 else ((i + 1, j), (i, j + 1)))
    cols = [(2, 2), (6, 2), (2, 6), (6, 6)]
    key = lambda m_: min(math.hypot((m_[0][0] + m_[1][0]) / 2 - cx, (m_[0][1] + m_[1][1]) / 2 - cy) for cx, cy in cols)
    mem.sort(key=key); N = len(mem); b = ''
    for k, (a, e) in reversed(list(enumerate(mem))):
        b += L(ox + a[0] * c, oy + a[1] * c, ox + e[0] * c, oy + e[1] * c, 'n-s1' if k < N / 3 else 'n-s2' if k < 2 * N / 3 else 'n-s3')
    for cx, cy in cols: b += f'<circle class="n-r" cx="{ox + cx * c}" cy="{oy + cy * c}" r="4"/>'
    b += hdim(ox, ox + n * c, oy + n * c + 9, '12 000')
    nx = 200
    b += T(nx, 22, f'{N} members, 2 lengths', 'b')
    for i, (k, lab) in enumerate([('n-s1', f'steps 001 to {N//3:03d}'), ('n-s2', f'steps {N//3+1:03d} to {2*N//3:03d}'), ('n-s3', f'steps {2*N//3+1:03d} to {N:03d}')]):
        b += L(nx, 38 + i * 14, nx + 22, 38 + i * 14, k) + T(nx + 28, 40.5 + i * 14, lab)
    b += notes(nx, 96, ['red: the four columns', 'the frame grows out', 'from them', 'one way of many'])
    return svg('', 380, 196, b, 'Plan of a roof frame 12 by 12 m on four columns, its 208 members drawn in three weights to show the order of assembly, outward from the columns. One way of many.')

DRAW = {'The Sheet': sheet_svg, 'The Bricks': bricks_svg, 'The Shadow': shadow_svg, 'The Loop': loop_svg, 'The Library': library_svg, 'The Bridge': bridge_svg,
        'The Ceiling': ceiling_svg, 'The Cards': cards_svg, 'The Weave': weave_svg, 'The Lattice': lattice_svg, 'The Ramp': ramp_svg, 'The Hull': hull_svg, 'The Mix': mix_svg,
        'The Fabric': fabric_svg, 'The Tile': tile_svg, 'The Hinge': hinge_svg, 'The Columns': columns_svg, 'The Offcuts': offcuts_svg, 'The Sequence': sequence_svg}
FAB = {2: 'The fabrication set. The Bridge: the cut list by stock length, a drilling drawing for each member type and the assembly sequence in 6 to 10 steps. The Ceiling: every baffle type at 1:10 with dimensions, and the baffle schedule (CSV).',
       3: 'The fabrication set. The Hull: one DXF per sheet (cut, engrave and drill layers) and the deviation report. The Mix: three typical floor plans at 1:200, and the apartment schedule (CSV).',
       4: 'The fabrication set. The Offcuts: the inventory (CSV), one DXF per offcut used and the parts schedule (CSV). The Sequence: the assembly schedule (CSV), and the assembly shown in 10 frames.'}

NX_CSS = r'''
.nx text{font:500 6.6px var(--mono);fill:var(--concrete);letter-spacing:.03em}.nx .b{font-weight:600;fill:var(--ink)}.nx .r{fill:var(--crimson)}.nx .w{fill:#fff;font-weight:700;font-size:6px}
.n-l{stroke:var(--ink);stroke-width:.8}.n-k{stroke:var(--ink);stroke-width:1.5;stroke-linecap:round}.n-k2{stroke:var(--graphite);stroke-width:2.3;stroke-linecap:round}.n-d{stroke:var(--concrete);stroke-width:.5}
.n-w{fill:#fff;stroke:var(--ink);stroke-width:.6}.n-y{fill:var(--marigold);stroke:var(--ink);stroke-width:.6}.n-g{fill:var(--graphite)}.n-c{fill:#bdbdb8;stroke:var(--ink);stroke-width:.6}.n-rr{fill:var(--crimson)}
.n-r{fill:var(--crimson)}.n-dot{fill:var(--ink)}.n-o{fill:#fff;stroke:var(--ink);stroke-width:.7}.n-sh{stroke:#a9a9a4;stroke-width:4.4;stroke-linecap:round}.n-rl{stroke:var(--crimson);stroke-width:1}
.n-arc{fill:none;stroke:var(--graphite);stroke-width:3.6}.n-bd{stroke:var(--ink);stroke-width:1.6}.n-deck{stroke:var(--marigold);stroke-width:4}.n-bf{stroke:var(--ink)}
.n-h{stroke:#fff;stroke-width:.35}.n-band{fill:none;stroke:var(--line);stroke-width:24;stroke-linejoin:miter}.n-tree{fill:none;stroke:var(--crimson);stroke-width:.7;stroke-dasharray:2 2}
.n-fr{fill:none;stroke:var(--ink);stroke-width:1.2}.n-fr2{fill:none;stroke:var(--ink);stroke-width:1.2;stroke-dasharray:4 3}.n-path{stroke:var(--line);stroke-width:21.6}
.n-s1{stroke:var(--ink);stroke-width:1.7}.n-s2{stroke:#8a8a86;stroke-width:1.1}.n-s3{stroke:#c9c9c4;stroke-width:.8}
.snb.tall .nx{max-width:560px}.snb.tall .nx.tallp{max-width:440px}
.setmk{display:inline-block;margin-left:10px;padding:3px 7px;border:1px solid currentColor}
@media print{.snb.tall .nx,.snb.tall .nx.tallp{max-width:none}}
'''
# a slight change of colour from set to set: the cover, the closing page and the order of the three level colours
THEME = {
 1: dict(tones='yrg', css=''),
 2: dict(tones='rgy', css='''.cover{background:var(--graphite)}.cover .r{background:var(--crimson);color:#fff}.cover .r ol{border-top-color:#fff}.cover .r ol li{border-bottom-color:#ffffff55}
.cover .r .dl{background:var(--marigold);color:var(--ink)}.cover h1{color:var(--marigold)}.end{background:var(--graphite)}.foot{background:var(--ink)}.grades{background:var(--crimson);color:#fff}.more{background:var(--crimson-deep)}
.desk{background:var(--marigold)}.desk .mono{color:var(--ink)}'''),
 3: dict(tones='gyr', css='''.cover{background:var(--marigold);color:var(--ink)}.cover .r{background:var(--graphite);color:#fff}.cover .r ol{border-top-color:#fff}.cover .r ol li{border-bottom-color:#ffffff55}
.cover .r .dl{background:var(--marigold);color:var(--ink)}.end{background:var(--marigold);color:var(--ink)}.end .reg{color:var(--ink)}.end .gl span{color:var(--crimson)}.foot{background:var(--graphite)}
.grades{background:var(--grey)}.more{background:var(--crimson);}.more .txt p{color:#f6dfe2}.more .last{color:var(--marigold)!important}.hl-y{color:var(--marigold)}'''),
 4: dict(tones='ygr', css='''.cover{background:var(--grey);color:var(--ink)}.cover h1{color:var(--crimson)}.cover .r{background:var(--crimson);color:#fff}.cover .r ol{border-top-color:#fff}.cover .r ol li{border-bottom-color:#ffffff55}
.cover .r .dl{background:var(--ink);color:#fff}.end{background:var(--graphite)}.foot{background:var(--crimson-deep)}.grades{background:var(--graphite);color:#fff}.grades .q{opacity:.6;color:var(--marigold)}
.more{background:var(--marigold);color:var(--ink)}.more .txt p,.more .lead{color:var(--ink)!important}.more .last{color:var(--crimson)!important}.hl-y{color:var(--crimson)}.desk{background:#fff;border-bottom:1px solid var(--line)}'''),
}

# ============================== the exercises of each set (sets.txt) ==============================
def read_sets(path):
    sets = {}
    for l in open(path, encoding='utf-8'):
        l = l.rstrip('\n')
        if not l: continue
        if l.startswith('#SET'): n, q = l[5:].split('|'); cur = sets[int(n)] = dict(q=q, b=[])
        elif l.startswith('@'): c, t, lead, tag = l[1:].split('|'); cur['b'].append(dict(c=c, name=t, brief=lead, tag=tag, have='', secs=[]))
        else:
            k, v = l.split('|', 1); b = cur['b'][-1]
            if k == 'H': b['have'] = v
            elif k == 'S': b['secs'].append([v, []])
            else: b['secs'][-1][1].append(v)
    return sets
e = lambda s: html.escape(s, quote=False).replace('×', '&#215;').replace('’', '&#8217;').replace('²', '&#178;').replace('°', '&#176;').replace('±', '&#177;')
SETS = read_sets(SETS_TXT)
uri = lambda p, mime: f'data:{mime};base64,' + base64.b64encode(open(os.path.join(PUB, p), 'rb').read()).decode()
FONTS = re.sub(r'url\(([^)]+\.woff2)\)', lambda m: f"url({uri('fonts/' + m.group(1), 'font/woff2')})" if os.path.isfile(os.path.join(PUB, 'fonts', m.group(1))) else 'url(about:blank)',
               open(os.path.join(PUB, 'fonts', 'ca-fonts.css'), encoding='utf-8').read())
FONTS = re.sub(r'/\*.*?\*/', '', FONTS, flags=re.S)
head, tail = SRC.split('# ============================== page ==============================')
os.makedirs(OUT, exist_ok=True)

for n in (1, 2, 3, 4):
    S = SETS[n]; pdf_name = f'Collaborative-Architecture-Design-Snippet-Set-{n:02d}-Draft.pdf'
    ns = {'__name__': 'snippet_set'}
    exec(compile(head, 'build_page.py', 'exec'), ns)
    for li_, d in enumerate(ns['DIVS']):
        d['tone'] = THEME[n]['tones'][li_]
        for si in (0, 1):
            b = S['b'][li_ * 2 + si]
            if b['tag'] == 'Live': assert d['snips'][si]['name'] == b['name']; continue      # kept exactly as on the live page
            d['snips'][si] = dict(code='AB'[si], name=b['name'], brief=e(b['brief']), dg=DRAW[b['name']], have=e(b['have']),
                                  b1=(e(b['secs'][0][0]), [e(x) for x in b['secs'][0][1]]), b2=(e(b['secs'][1][0]), [e(x) for x in b['secs'][1][1]]))
        if li_ == 2 and n in FAB: assert d['send'][1].startswith('The fabrication set.'); d['send'][1] = FAB[n]
    if not SITE_MODE: ns['PDF'] = pdf_name
    out_html = os.path.join(OUT, f'design-snippet-set-{n:02d}.html')
    t2 = tail.replace("DV = '\\n'.join(division(d) for d in DIVS)", "CSS = CSS + EXTRA_CSS\nDV = '\\n'.join(division(d) for d in DIVS)")
    t2 = t2.replace("open(sys.argv[1], 'w', encoding='utf-8').write(HTML)", '')
    assert 'EXTRA_CSS' in t2 and 'sys.argv' not in t2
    ns['EXTRA_CSS'] = NX_CSS + THEME[n]['css']
    exec(compile(t2, 'build_page.py', 'exec'), ns)
    H = ns['HTML']
    assert H.count('Download PDF') == 1 and '<a class="dl" ' not in H      # 30 November 2026 (Mujib): no Download PDF in the header
    H = H.replace('<p class="mono">Careers &#183; Mumbai | Riyadh</p>', f'<p class="mono">Careers &#183; Mumbai | Riyadh<span class="setmk">Set {n:02d}</span></p>', 1)
    assert H.count('class="setmk"') == 1
    SITE_H = H
    # the draft stands on its own: fonts and logo inside the file, links to the live site in full, the PDF beside it
    H = H.replace('<link rel="stylesheet" href="/fonts/ca-fonts.css">', f'<style>{FONTS}</style>')
    H = H.replace('/img/logo-224.png', uri('img/logo-224.png', 'image/png')).replace('/img/logo-640.png', uri('img/logo-640.png', 'image/png'))
    H = H.replace('href="/studio/#careers"', 'href="https://collaborativearchitecture.com/studio/#careers"').replace('class="brand" href="/"', 'class="brand" href="https://collaborativearchitecture.com/"')
    H = H.replace('<link rel="icon" href="/favicon.ico" sizes="any"><link rel="apple-touch-icon" href="/apple-touch-icon.png">', '<meta name="robots" content="noindex">')
    if not SITE_MODE: H = H.replace('<title>Design Snippet:', f'<title>Draft, set {n:02d} &#183; Design Snippet:', 1)
    assert 'href="/' not in H.replace('href="/design-snippet/', '') and 'src="/' not in H, n
    open(out_html, 'w', encoding='utf-8').write(H)
    pdf_out = os.path.join(OUT, pdf_name)
    if SITE_MODE:
        d0 = os.path.join(OUT, 'design-snippet'); os.makedirs(os.path.join(d0, 'sets'), exist_ok=True)
        site_html = os.path.join(d0, 'index.html') if n == 1 else os.path.join(d0, 'sets', f'set-{n:02d}.html')
        pdf_out = os.path.join(d0, 'Collaborative-Architecture-Design-Snippet.pdf') if n == 1 else os.path.join(d0, 'sets', f'Collaborative-Architecture-Design-Snippet-Set-{n:02d}.pdf')
        open(site_html, 'w', encoding='utf-8').write(SITE_H)
    subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--no-pdf-header-footer', f'--print-to-pdf={pdf_out}',
                    '--virtual-time-budget=5000', 'file://' + os.path.abspath(out_html)], check=True, capture_output=True)
    if SITE_MODE: os.remove(out_html)
    print('set', n, [b['name'] for b in S['b']], os.path.getsize(pdf_out))
