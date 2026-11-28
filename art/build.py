"""Generates every animated SVG in assets/ (stdlib only). Run: python3 art/build.py
Pixel text is drawn as rects (GitHub's <img> sandbox has no web fonts); Urdu comes from
art/urdu_paths.json, made once by art/urdu.py. All motion is CSS so prefers-reduced-motion can stop it.
The page is one night: panels lighten from isha (hero) to fajr (footer) as you scroll."""
import html, json, math, pathlib, random
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
URDU = json.loads((ROOT / "art" / "urdu_paths.json").read_text())

GOLD, CREAM, ROSE, TEAL, INK = "#e8b75a", "#f6e7c1", "#e0708a", "#5fd3c6", "#07061a"
LAV, DIM = "#a99bd6", "#7d70b8"
NIGHT = ["#0e0b29", "#111034", "#14163f", "#18204b"]  # panel fills, darkest first

# ---------- 5x7 pixel font ----------
_F = """A .###. #...# #...# ##### #...# #...# #...#
B ####. #...# #...# ####. #...# #...# ####.
C .###. #...# #.... #.... #.... #...# .###.
D ####. #...# #...# #...# #...# #...# ####.
E ##### #.... #.... ####. #.... #.... #####
F ##### #.... #.... ####. #.... #.... #....
G .###. #...# #.... #.### #...# #...# .####
H #...# #...# #...# ##### #...# #...# #...#
I ##### ..#.. ..#.. ..#.. ..#.. ..#.. #####
J ..### ...#. ...#. ...#. ...#. #..#. .##..
K #...# #..#. #.#.. ##... #.#.. #..#. #...#
L #.... #.... #.... #.... #.... #.... #####
M #...# ##.## #.#.# #.#.# #...# #...# #...#
N #...# #...# ##..# #.#.# #..## #...# #...#
O .###. #...# #...# #...# #...# #...# .###.
P ####. #...# #...# ####. #.... #.... #....
Q .###. #...# #...# #...# #.#.# #..#. .##.#
R ####. #...# #...# ####. #.#.. #..#. #...#
S .#### #.... #.... .###. ....# ....# ####.
T ##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..
U #...# #...# #...# #...# #...# #...# .###.
V #...# #...# #...# #...# #...# .#.#. ..#..
W #...# #...# #...# #.#.# #.#.# #.#.# .#.#.
X #...# #...# .#.#. ..#.. .#.#. #...# #...#
Y #...# #...# .#.#. ..#.. ..#.. ..#.. ..#..
Z ##### ....# ...#. ..#.. .#... #.... #####
0 .###. #...# #..## #.#.# ##..# #...# .###.
1 ..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.
2 .###. #...# ....# ...#. ..#.. .#... #####
3 ####. ....# ....# .###. ....# ....# ####.
4 ...#. ..##. .#.#. #..#. ##### ...#. ...#.
5 ##### #.... ####. ....# ....# #...# .###.
6 .###. #.... #.... ####. #...# #...# .###.
7 ##### ....# ...#. ..#.. .#... .#... .#...
8 .###. #...# #...# .###. #...# #...# .###.
9 .###. #...# #...# .#### ....# ....# .###.
. ..... ..... ..... ..... ..... ..... ..#..
, ..... ..... ..... ..... ..... ..#.. .#...
- ..... ..... ..... .###. ..... ..... .....
· ..... ..... ..... ..#.. ..... ..... .....
' ..#.. ..#.. ..... ..... ..... ..... .....
( ...#. ..#.. .#... .#... .#... ..#.. ...#.
) .#... ..#.. ...#. ...#. ...#. ..#.. .#...
/ ....# ....# ...#. ..#.. .#... #.... #....
+ ..... ..#.. ..#.. ##### ..#.. ..#.. .....
& .##.. #..#. #.#.. .#... #.#.# #..#. .##.#
: ..... ..#.. ..... ..... ..... ..#.. .....
! ..#.. ..#.. ..#.. ..#.. ..#.. ..... ..#..
> .#... ..#.. ...#. ....# ...#. ..#.. .#...
? .###. #...# ....# ...#. ..#.. ..... ..#..
* ..... #.#.# .###. ##### .###. #.#.# ....."""
FONT = {ln[0]: ln[2:].split() for ln in _F.splitlines()}
FONT[" "] = ["....."] * 7
_L = """a ..... ..... .###. ....# .#### #...# .#### ..... .....
b #.... #.... ####. #...# #...# #...# ####. ..... .....
c ..... ..... .###. #.... #.... #...# .###. ..... .....
d ....# ....# .#### #...# #...# #...# .#### ..... .....
e ..... ..... .###. #...# ##### #.... .###. ..... .....
f ..##. .#..# .#... ###.. .#... .#... .#... ..... .....
g ..... ..... .#### #...# #...# #...# .#### ....# .###.
h #.... #.... ####. #...# #...# #...# #...# ..... .....
i ..#.. ..... .##.. ..#.. ..#.. ..#.. .###. ..... .....
j ...#. ..... ..##. ...#. ...#. ...#. ...#. #..#. .##..
k #.... #.... #..#. #.#.. ##... #.#.. #..#. ..... .....
l .##.. ..#.. ..#.. ..#.. ..#.. ..#.. .###. ..... .....
m ..... ..... ##.#. #.#.# #.#.# #.#.# #.#.# ..... .....
n ..... ..... ####. #...# #...# #...# #...# ..... .....
o ..... ..... .###. #...# #...# #...# .###. ..... .....
p ..... ..... ####. #...# #...# #...# ####. #.... #....
q ..... ..... .#### #...# #...# #...# .#### ....# ....#
r ..... ..... #.##. ##..# #.... #.... #.... ..... .....
s ..... ..... .#### #.... .###. ....# ####. ..... .....
t .#... .#... ###.. .#... .#... .#..# ..##. ..... .....
u ..... ..... #...# #...# #...# #..## .##.# ..... .....
v ..... ..... #...# #...# #...# .#.#. ..#.. ..... .....
w ..... ..... #...# #...# #.#.# #.#.# .#.#. ..... .....
x ..... ..... #...# .#.#. ..#.. .#.#. #...# ..... .....
y ..... ..... #...# #...# #...# #...# .#### ....# .###.
z ..... ..... ##### ...#. ..#.. .#... ##### ..... ....."""
FONT |= {ln[0]: ln[2:].split() for ln in _L.splitlines()}  # lowercase, 9 rows: 2 for descenders


def runs(cells):
    """{(x,y)} -> list of (x,y,len) horizontal runs."""
    out, rows = [], {}
    for x, y in cells:
        rows.setdefault(y, []).append(x)
    for y, xs in rows.items():
        xs.sort()
        start = prev = xs[0]
        for x in xs[1:] + [None]:
            if x != prev + 1:
                out.append((start, y, prev - start + 1))
                start = x
            prev = x if x is not None else prev
    return out


def cells_d(cells, px=1, ox=0, oy=0):
    return "".join(f"M{ox+x*px:g} {oy+y*px:g}h{n*px:g}v{px:g}h{-n*px:g}z" for x, y, n in runs(cells))


def text_w(s, px):
    return (len(s) * 6 - 1) * px


def text(s, x, y, px, fill, cls="", anchor="start", upper=True):
    s = s.upper() if upper else s
    x -= {"start": 0, "middle": text_w(s, px) / 2, "end": text_w(s, px)}[anchor]
    cells = {(i * 6 + c, r) for i, ch in enumerate(s) for r, row in enumerate(FONT[ch]) for c, v in enumerate(row) if v == "#"}
    c = f' class="{cls}"' if cls else ""
    return f'<path{c} fill="{fill}" d="{cells_d(cells, px, x, y)}"/>'


def wrap(s, n):
    lines, cur = [], ""
    for w in s.split():
        if cur and len(cur) + 1 + len(w) > n:
            lines.append(cur); cur = w
        else:
            cur = f"{cur} {w}".strip()
    return lines + [cur]


def urdu(key, x, base, size, fill, anchor="start", cls=""):
    """Shaped Urdu at a shared font scale (size = px per em) on baseline `base`, so words match weight."""
    g = URDU[key]
    x0, _, x1, _ = g["box"]
    s = size / 1000
    x -= {"start": 0, "middle": (x1 - x0) * s / 2, "end": (x1 - x0) * s}[anchor]
    c = f' class="{cls}"' if cls else ""
    return (f'<path{c} fill="{fill}" shape-rendering="auto" transform="translate({x - x0*s:.1f} {base - g["asc"]*s:.1f}) '
            f'scale({s:.4f})" d="{g["d"]}"/>')


def sprite(art, px, ox, oy, palette):
    """ASCII sprite -> one path per palette char."""
    by = {}
    for y, row in enumerate(art.strip("\n").splitlines()):
        for x, ch in enumerate(row):
            if ch in palette:
                by.setdefault(ch, set()).add((x, y))
    return "".join(f'<path fill="{palette[k]}" d="{cells_d(v, px, ox, oy)}"/>' for k, v in by.items())


def svg(w, h, body, css, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'shape-rendering="crispEdges" role="img"><title>{html.escape(title)}</title><style>{css}'
            "@media (prefers-reduced-motion: reduce){*{animation:none!important}}</style>"
            f"{body}</svg>")


def outline(w, h):
    return f"M8 0h{w-16}v4h4v4h4v{h-16}h-4v4h-4v4h-{w-16}v-4h-4v-4h-4v-{h-16}h4v-4h4z"


def frame(w, h, fill, edge="#2a2160"):
    """Dark panel with stepped pixel corners, so it reads on GitHub light and dark themes."""
    return (f'<path fill="{edge}" d="{outline(w, h)}"/>'
            f'<path fill="{fill}" d="M8 4h{w-16}v4h4v{h-16}h-4v4h-{w-16}v-4h-4v-{h-16}h4z"/>')


def clipped(w, h, body):
    """Full-bleed art clipped to the same stepped corners as the framed panels."""
    return f'<defs><clipPath id="clip"><path d="{outline(w, h)}"/></clipPath></defs><g clip-path="url(#clip)">{body}</g>'


rnd = random.Random(1947)


def stars(n, w, h, px=3, keepout=(), y0=10):
    out, i = [], 0
    while len(out) < n:
        x, y = rnd.randrange(14, w - 14), rnd.randrange(y0, h)
        if any(a - 6 <= x <= c + 6 and b - 6 <= y <= d + 6 for a, b, c, d in keepout):
            continue
        size = px if rnd.random() < .8 else px * 2 - 1
        out.append(f'<rect class="tw{i % 3}" x="{x}" y="{y}" width="{size}" height="{size}" fill="{CREAM}" style="animation-delay:-{rnd.random()*6:.1f}s"/>')
        i += 1
    return "".join(out)


STAR_CSS = (".tw0{animation:tw 4s steps(2) infinite}.tw1{animation:tw 6s steps(3) infinite}.tw2{opacity:.5}"
            "@keyframes tw{0%,100%{opacity:1}50%{opacity:.15}}")


# ---------- Lahore architecture ----------
def onion(cx, base, r, drum=0):
    """Mughal onion dome on a drum: bulb wider than its neck, pointed finial."""
    c = {(x, y) for x in range(cx - r + 1, cx + r) for y in range(base - drum, base + 1)}
    b = base - drum
    c |= {(x, y) for x in range(cx - r, cx + r + 1) for y in range(b - 2 * r, b + 1)
          if ((x - cx) / r) ** 2 + ((y - (b - r)) / r) ** 2 <= 1.05}
    for k in range(r // 2 + 2):  # finial
        c.add((cx, b - 2 * r - k))
    c |= {(cx - 1, b - 2 * r), (cx + 1, b - 2 * r)}
    return c


def minaret(cx, top, base, w=3):
    c = {(x, y) for x in range(cx - w // 2, cx - w // 2 + w) for y in range(top, base)}
    for ring in [top + (base - top) * f // 4 for f in (1, 2, 3)]:  # three balconies, like the real ones
        c |= {(x, ring) for x in range(cx - w // 2 - 1, cx - w // 2 + w + 1)}
    c |= {(x, top - 1) for x in range(cx - w // 2 - 1, cx - w // 2 + w + 1)}  # chhatri platform
    c |= {(x, top - 2) for x in range(cx - w // 2 - 1, cx - w // 2 + w + 1) if (x - cx) % 2 == 0}  # pillars
    return c, onion(cx, top - 3, w // 2 + 2)


def badshahi(cx, ground):
    """Badshahi Mosque front: plinth, prayer hall with 5 pointed bays a side, tall pishtaq,
    three domes on drums, 4 minarets. Returns (body, domes, lit arches)."""
    body, domes = set(), set()
    body |= {(x, y) for x in range(cx - 50, cx + 51) for y in range(ground - 6, ground)}  # plinth, wider than the outer minarets
    body |= {(x, y) for x in range(cx - 34, cx + 35) for y in range(ground - 20, ground - 6)}  # hall
    body |= {(x, y) for x in range(cx - 12, cx + 13) for y in range(ground - 34, ground - 6)}  # pishtaq
    for gx in (cx - 12, cx + 12):  # guldasta finials
        body |= {(gx, y) for y in range(ground - 37, ground - 34)}
    domes |= onion(cx, ground - 30, 9, drum=6) | onion(cx - 23, ground - 20, 6, drum=3) | onion(cx + 23, ground - 20, 6, drum=3)
    for mx, top, base, w in [(cx - 34, ground - 30, ground - 6, 3), (cx + 34, ground - 30, ground - 6, 3),
                             (cx - 46, ground - 50, ground, 5), (cx + 46, ground - 50, ground, 5)]:
        m, d = minaret(mx, top, base, w)
        body |= m; domes |= d
    lit = set()
    for side in (-1, 1):
        for off in (15, 19, 23, 27, 31):
            ax = cx + side * off
            lit |= {(ax + dx, y) for dx in (-1, 0, 1) for y in range(ground - 15, ground - 8)}
            lit.add((ax, ground - 16))  # pointed top
    for y in range(ground - 30, ground - 8):  # central iwan, tapering to a point
        half = 5 if y > ground - 25 else max(0, 5 - (ground - 25 - y))
        lit |= {(x, y) for x in range(cx - half, cx + half + 1)}
    domes -= body  # pishtaq hides the drum
    return body - lit, domes, lit


def rim(cells):
    """Top-most cell of each column: moonlight catching the marble."""
    top = {}
    for x, y in cells:
        top[x] = min(top.get(x, y), y)
    return {(x, y) for x, y in top.items()}


def city(x0, x1, ground, lo, hi):
    blocks, wins = set(), []
    x = x0
    while x < x1:
        w = rnd.randrange(5, 11)
        top = ground - rnd.randrange(lo, hi)
        blocks |= {(i, j) for i in range(x, min(x + w, x1)) for j in range(top, ground)}
        if rnd.random() < .3:
            blocks |= onion(x + w // 2, top, 2)
        for wy in range(top + 2, ground - 2, 3):
            for wx in range(x + 1, min(x + w, x1) - 1, 2):
                if rnd.random() < .18:
                    wins.append((wx, wy))
        x += w
    return blocks, wins


def kite(cx, cy, a, b, cls, delay, end):
    k = """
....A....
...AAA...
..AAAAA..
.AAAAAAA.
BBBBBBBBB
.BBBBBBB.
..BBBBB..
...BBB...
....B....
...BBB...
"""
    tail = f'<path fill="none" stroke="{CREAM}" stroke-width="1.5" opacity=".7" d="M{cx+12} {cy+30} q6 10 -2 18 q-8 8 2 16"/>'
    ex, ey = end
    string = f'<path fill="none" stroke="{CREAM}" stroke-width="1" opacity=".3" shape-rendering="auto" d="M{cx+13} {cy+20} Q{cx+30} {(cy+ey)/2+40} {ex} {ey}"/>'
    return (f'{string}<g class="{cls}" style="animation-delay:{delay}s">'
            f'{sprite(k, 3, cx, cy, {"A": a, "B": b})}{tail}<path fill="{INK}" opacity=".4" d="M{cx+12} {cy}h1v27h-1z"/></g>')


LANTERN = ".H.\nOOO\nOYO\nOYO\nOOO\n.R."
LAMP_PAL = {"H": "#5a3a1a", "O": "#e2763a", "Y": "#ffd77a", "R": "#a63a2a"}


def lantern(x, y, dur, delay):
    return (f'<g class="lan" style="animation-duration:{dur}s;animation-delay:-{delay}s">'
            f'<circle cx="{x+6}" cy="{y+10}" r="12" fill="{GOLD}" opacity=".18" shape-rendering="auto"/>'
            f'{sprite(LANTERN, 4, x, y, LAMP_PAL)}</g>')


def havelis(x0, x1, ground, lo, hi, far=False):
    """Old-city skyline: crenellated parapets, jharoka bays, chhatris, rooftop tanks, lit arched windows."""
    blocks, wins = set(), []
    x = x0
    while x < x1:
        w = rnd.randrange(6, 13)
        xe = min(x + w, x1)
        top = ground - rnd.randrange(lo, hi)
        blocks |= {(i, j) for i in range(x, xe) for j in range(top, ground)}
        blocks |= {(i, top - 1) for i in range(x, xe) if (i - x) % 2 == 0}  # crenellation
        r = rnd.random()
        if r < .25:
            blocks |= onion(x + w // 2, top - 1, 2, drum=1)  # chhatri
        elif r < .45 and not far:
            blocks |= {(i, j) for i in range(x + 1, x + 4) for j in range(top - 3, top - 1)}  # water tank
        if not far and w >= 8 and rnd.random() < .6:  # jharoka bay: projects one cell, with an eave
            jy = top + 3
            blocks |= {(i, j) for i in range(x + 2, x + 6) for j in range(jy, jy + 4)} | {(i, jy - 1) for i in range(x + 1, x + 7)}
            wins += [(x + 3, jy + 1), (x + 4, jy + 1), (x + 3, jy + 2), (x + 4, jy + 2)]
        for wy in range(top + 3, ground - 3, 4):
            for wx in range(x + 1, xe - 1, 3):
                if rnd.random() < (.08 if far else .2):
                    wins += [(wx, wy), (wx, wy + 1)]  # tall arched window
        x = xe + (1 if far and rnd.random() < .3 else 0)
    return blocks, wins


def minar_e_pakistan(cx, ground, top):
    c = {(x, y) for x in range(cx - 8, cx + 9) for y in range(ground - 3, ground)}  # platform
    c |= {(x, y) for x in range(cx - 6, cx + 7) for y in range(ground - 7, ground - 3) if abs(x - cx) % 3 != 2 or y > ground - 5}  # petals
    mid = (top + ground - 7) // 2
    for y in range(top, ground - 7):
        half = 1 if y < mid else 2
        c |= {(x, y) for x in range(cx - half, cx + half + 1)}
    for ring in (top + 4, mid, mid + 8):
        c |= {(x, ring) for x in range(cx - 3, cx + 4)}
    return c | onion(cx, top, 2)


def hero():
    W, H, P = 1000, 440, 4
    G = 98  # rooftop row, in 4px cells
    defs = ('<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" class="s0"/><stop offset=".55" class="s1"/><stop offset="1" class="s2"/></linearGradient>'
            f'<radialGradient id="moonglow"><stop offset="0" stop-color="{CREAM}" stop-opacity=".3"/><stop offset="1" stop-color="{CREAM}" stop-opacity="0"/></radialGradient></defs>')
    mx, my = 226, 15  # moon, in cells: high in the clear corner above the figure
    moon = {(x, y) for x in range(mx - 10, mx + 11) for y in range(my - 10, my + 11) if (x - mx) ** 2 + (y - my) ** 2 <= 90} \
        - {(x, y) for x in range(mx - 10, mx + 15) for y in range(my - 14, my + 11) if (x - mx - 4) ** 2 + (y - my + 3) ** 2 <= 72}
    mosque, domes, arches = badshahi(150, G - 3)  # plinth sits on the roofline
    tomb = {(x, y) for x in range(76, 86) for y in range(G - 12, G - 3)} | onion(81, G - 12, 3, drum=1)  # Iqbal's tomb, Hazuri Bagh
    minar = minar_e_pakistan(50, G - 3, 46)
    far_l, fwl = havelis(0, 100, G - 3, 16, 26, far=True)
    far_r, fwr = havelis(196, 250, G - 3, 8, 16, far=True)
    near_l, nwl = havelis(0, 74, G - 3, 7, 16)
    near_r, nwr = havelis(206, 250, G - 3, 4, 9)
    roof = {(x, y) for x in range(250) for y in range(G, 110)} | {(x, G - 1) for x in range(250)} \
        | {(x, G - 2) for x in range(250) if x % 3 == 0} | {(x, G - 3) for x in range(250)}
    wins = "".join(f'<rect class="win{i%3}" x="{x*P}" y="{y*P}" width="{P}" height="{P}" fill="{GOLD}"/>' for i, (x, y) in enumerate(nwl + nwr))
    fwins = f'<path fill="{GOLD}" opacity=".45" d="{cells_d(set(fwl + fwr), P)}"/>'

    keep = [(40, 40, 730, 100), (40, 104, 720, 135), (40, 135, 400, 165), (850, 10, 960, 120)]
    scene = (f'<rect width="{W}" height="{H}" fill="url(#sky)"/>'
             + f'<g class="night">{stars(80, W, 250, keepout=keep)}</g>'
             + f'<g class="moon"><circle cx="{mx*P}" cy="{my*P}" r="64" fill="url(#moonglow)" shape-rendering="auto"/><path fill="{CREAM}" d="{cells_d(moon, P)}"/></g>'
             + kite(866, 196, ROSE, "#8a2b5a", "k1", 0, (1000, 360))
             + kite(690, 196, TEAL, "#1f6f6a", "k2", -2, (1000, 300))
             + kite(110, 200, GOLD, "#a2622a", "k1", -4, (0, 330))
             + "".join(lantern(x, y, d, dl) for x, y, d, dl in [(300, 330, 22, 0), (470, 340, 26, 8), (960, 330, 24, 4), (130, 340, 28, 14), (690, 345, 25, 18)])
             + f'<path fill="#221a4e" d="{cells_d(far_l | far_r, P)}"/>{fwins}<path fill="#2c2566" d="{cells_d(minar, P)}"/>'
             + f'<path fill="{CREAM}" opacity=".4" d="{cells_d(rim(minar), P)}"/>'
             + f'<path fill="#4a2232" d="{cells_d(tomb, P)}"/>'
             + f'<path fill="#ffb86b" opacity=".6" class="arch" d="{cells_d(arches, P)}"/>'
             + f'<path fill="#130f33" d="{cells_d(mosque, P)}"/>'
             + f'<path fill="#3a3270" d="{cells_d(domes, P)}"/><path fill="{CREAM}" opacity=".5" d="{cells_d(rim(domes), P)}"/>'
             + f'<path fill="#17123d" d="{cells_d(near_l | near_r, P)}"/><g class="dim">{wins}</g>'
             + f'<path fill="{INK}" d="{cells_d(roof, P)}"/>'
             + text("ZEESHAN HAMID", 48, 46, 6, CREAM)
             + urdu("name", 48 + text_w("ZEESHAN HAMID", 6) + 26, 80, 43, GOLD)
             + text("FORWARD DEPLOYED AI ENGINEER", 50, 110, 3, TEAL)
             + text("UNDER IQBAL'S SKY", 50, 140, 3, "#e6dcff"))
    hold = "22s ease-in-out 4s 1 forwards"
    css = (STAR_CSS
           + f".s0{{stop-color:#070620;animation:s0 {hold}}}.s1{{stop-color:#1b1048;animation:s1 {hold}}}.s2{{stop-color:#3a1a5c;animation:s2 {hold}}}"
           "@keyframes s0{to{stop-color:#2a3a6e}}@keyframes s1{to{stop-color:#8c7fb0}}"
           "@keyframes s2{50%{stop-color:#6b4b8f}to{stop-color:#e9d8c8}}"  # fajr: pale band, not sunrise orange
           f".night{{animation:night {hold}}}@keyframes night{{to{{opacity:.15}}}}"
           f".moon{{animation:moon {hold}}}@keyframes moon{{to{{opacity:.35;transform:translateY(20px)}}}}"
           f".dim{{animation:dim {hold}}}@keyframes dim{{to{{opacity:.5}}}}"
           ".k1,.k2{transform-box:fill-box;transform-origin:50% 70%}"
           ".k1{animation:k1 7s ease-in-out infinite}.k2{animation:k2 9s ease-in-out infinite}"
           "@keyframes k1{0%,100%{transform:rotate(-5deg)}50%{transform:rotate(6deg)}}"
           "@keyframes k2{0%,100%{transform:rotate(4deg)}50%{transform:rotate(-7deg)}}"
           ".lan{animation:lan 24s linear infinite}@keyframes lan{0%{transform:translate(0,0);opacity:0}10%{opacity:1}80%{opacity:.8}100%{transform:translate(-60px,-340px);opacity:0}}"
           ".win0{animation:win 23s steps(1) infinite}.win1{animation:win 31s steps(1) infinite;animation-delay:-11s}.win2{opacity:.75}"
           "@keyframes win{0%,88%{opacity:1}90%,100%{opacity:.2}}"
           ".arch{animation:arch 6s ease-in-out infinite}@keyframes arch{50%{opacity:.45}}"
)
    return svg(W, H, defs + clipped(W, H, scene), css,
               "Pixel art for Zeeshan Hamid, forward deployed AI engineer: a rooftop at night; Badshahi Mosque, Iqbal's tomb and Minar-e-Pakistan behind; kites and lanterns; the sky turning to fajr")


# ---------- shared section system: every middle panel uses this ----------
PANEL = NIGHT[0]


def section_head(idx, title, w, y=34):
    """'01  TITLE ———' : one heading style for every section."""
    tx = 48 + text_w(idx, 3) + 22
    rule_x = tx + text_w(title, 3) + 22
    return (text(idx, 48, y, 3, GOLD) + text(title, tx, y, 3, CREAM)
            + f'<rect x="{rule_x}" y="{y+9}" width="{w-48-rule_x}" height="3" fill="#2a2160"/>')


# ---------- 01 beyond the stars: flying through stars toward another world ----------
def beyond():
    W, H, P = 1000, 440, 4
    vx, vy = 500, 330  # vanishing point, just above the new world's horizon
    warp = []
    for i in range(70):
        a = rnd.uniform(0, 2 * math.pi)
        d = rnd.uniform(380, 700)
        warp.append(f'<rect class="wp" x="{vx-1}" y="{vy-1}" width="3" height="3" fill="{CREAM}" '
                    f'style="--dx:{d*math.cos(a):.0f}px;--dy:{d*math.sin(a)*.7:.0f}px;animation-delay:-{rnd.uniform(0, 8):.2f}s"/>')
    pcx, pcy, pr = 125, 228, 132  # planet in cells, mostly below the frame
    world = {(x, y) for x in range(250) for y in range(94, 110) if (x - pcx) ** 2 + (y - pcy) ** 2 <= pr * pr}
    rim_ = rim(world)
    band = {(x, y) for x, y in world if (y + (x // 9) % 2) % 4 == 0}
    defs = (f'<defs><radialGradient id="atm" cx=".5" cy="1" r=".6"><stop offset="0" stop-color="{TEAL}" stop-opacity=".35"/>'
            f'<stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></radialGradient></defs>')
    body = (defs + frame(W, H, PANEL)
            + f'<rect class="atm" x="12" y="200" width="{W-24}" height="{H-212}" fill="url(#atm)"/>'
            + "".join(warp)
            + f'<path fill="#1c1d52" d="{cells_d(world, P)}"/><path fill="#26286a" d="{cells_d(band, P)}"/>'
            + f'<path fill="{TEAL}" opacity=".7" d="{cells_d(rim_, P)}"/>'
            + section_head("01", "BEYOND THE STARS", W)
            + f'<g class="l1">{urdu("line1", W/2, 132, 33, CREAM, "middle")}</g>'
            + f'<g class="l2">{urdu("line2", W/2, 204, 33, GOLD, "middle")}</g>'
            + f'<g class="l3">{text("PAST EVERY STAR, ANOTHER WORLD.", W/2, 238, 4, CREAM, anchor="middle")}'
            + text("PAST EVERY TEST, A GREATER ONE.", W / 2, 278, 4, CREAM, anchor="middle")
            + text("ALLAMA IQBAL · BAL-E-JIBRIL, 1935", W / 2, 324, 2, LAV, anchor="middle") + "</g>")
    # frame drawn first, so keep content inside the border
    css = (".wp{transform-box:fill-box;transform-origin:center;transform:translate(calc(var(--dx)*.5),calc(var(--dy)*.5));"
           "animation:wp 8s cubic-bezier(.5,0,1,1) infinite}"
           "@keyframes wp{0%{transform:translate(0,0) scale(.3);opacity:0}20%{opacity:.9}100%{transform:translate(var(--dx),var(--dy)) scale(1.8);opacity:0}}"
           ".atm{animation:atm 10s ease-in-out infinite}@keyframes atm{50%{opacity:.6}}"
           ".l1,.l2,.l3{animation:in 2.4s ease-out both}.l2{animation-delay:1.4s}.l3{animation-delay:2.8s}"
           "@keyframes in{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}")
    return svg(W, H, clipped(W, H, body), css,
               "Allama Iqbal: Sitaron se aage jahan aur bhi hain, abhi ishq ke imtihan aur bhi hain. Past every star, another world. Past every test, a greater one.")


# ---------- 02 other worlds: each project is a small living system ----------
# Add a project = add a row. `flow` = icons left to right; `screen` = the animated output.
SYSTEMS = [
    dict(slug="apsis", kicker="FLAGSHIP · HEALTH AI", title="APSIS", accent=TEAL,
         sub="Talk to your health.", desc="AI that never invents a number.",
         flow=[("watch", "WATCH"), ("db", "DATA"), ("ai", "AI")], screen="rings",
         tags="NEXT.JS · SUPABASE · MCP", status="PRIVATE"),
    dict(slug="repo-intel", kicker="DEV TOOLS · AI DOCS", title="REPO INTELLIGENCE", accent="#9d8cf0",
         sub="Docs that keep up.", desc="Indexes code locally and keeps docs fresh.",
         flow=[("code", "CODE"), ("scan", "INDEX"), ("ai", "AI")], screen="docs",
         tags="VS CODE · CLI · 5 LANGS", status="PRIVATE"),
    dict(slug="secret-manager", kicker="SECURITY · ZERO-KNOWLEDGE", title="SECRET MANAGER", accent=GOLD,
         sub="Read once, then gone.", desc="Encrypted in-browser. Server never sees it.",
         flow=[("lock", "LOCK"), ("server", "SERVER"), ("eye", "VIEW")], screen="burn",
         tags="AES-256-GCM · WEB CRYPTO", status="SOURCE >"),
    dict(slug="logsmate", kicker="GEN AI · RAG", title="LOGSMATE", accent=ROSE,
         sub="Your logs, explained.", desc="LLM + RAG finds the anomaly and says why.",
         flow=[("logs", "LOGS"), ("db", "RAG"), ("ai", "LLM")], screen="term",
         tags="CHROMA · FASTAPI · LLMS", status="SOURCE >"),
]

ICONS = {  # 8x8 pixel icons
    "watch": "..####..\n..#..#..\n.######.\n.#....#.\n.#.##.#.\n.#....#.\n.######.\n..####..",
    "db": "..####..\n.#....#.\n..####..\n.#....#.\n..####..\n.#....#.\n..####..\n........",
    "ai": ".#.##.#.\n########\n.#....#.\n##.##.##\n.#.##.#.\n##....##\n########\n.#.##.#.",
    "code": "........\n.#....#.\n#......#\n#..##..#\n#......#\n.#....#.\n........\n........",
    "scan": ".####...\n#....#..\n#....#..\n#....#..\n.####...\n....##..\n.....##.\n......##",
    "lock": "..####..\n.#....#.\n.#....#.\n########\n###..###\n###..###\n########\n........",
    "server": "########\n#.#....#\n########\n#.#....#\n########\n#.#....#\n########\n........",
    "eye": "........\n..####..\n.#....#.\n#..##..#\n#..##..#\n.#....#.\n..####..\n........",
    "logs": "######..\n#....##.\n#.##..#.\n#.....#.\n#.###.#.\n#.....#.\n#.##..#.\n#######.",
}


def screen(kind, x, y, w, h, accent):
    """Tiny animated product output. Base styles are the end state, so reduced motion shows the result."""
    out = f'<path fill="#1c1a48" d="M{x+4} {y}h{w-8}v4h4v{h-8}h-4v4h-{w-8}v-4h-4v-{h-8}h4z"/>'
    if kind == "rings":  # Apsis: three activity rings closing, a heart line under them
        for k, (r, c) in enumerate([(26, TEAL), (19, GOLD), (12, ROSE)]):
            cx, cy = x + 38, y + 40
            out += (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{c}" stroke-opacity=".2" stroke-width="5" shape-rendering="auto"/>'
                    f'<circle class="ring" style="animation-delay:{k*.3}s" cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{c}" stroke-width="5" '
                    f'pathLength="100" stroke-dasharray="78 100" transform="rotate(-90 {cx} {cy})" shape-rendering="auto"/>')
        out += text("72", x + 82, y + 20, 3, CREAM) + text("BPM", x + 122, y + 26, 2, DIM)
        out += f'<path class="beat" fill="none" stroke="{ROSE}" stroke-width="3" d="M{x+80} {y+60}h14l5 -12l6 22l5 -10h12l4 -6l4 6h18"/>'
        out += text("SLEEP 7H", x + 82, y + 76, 2, LAV)
    elif kind == "docs":  # Repo Intelligence: a code line changes, the doc line rewrites to match
        for k, wl in enumerate([40, 56, 30, 48, 36]):
            out += f'<rect x="{x+12}" y="{y+14+k*14}" width="{wl}" height="6" fill="{"#9d8cf0" if k != 2 else GOLD}" {"class=\"chg\"" if k == 2 else ""} opacity=".8"/>'
        out += f'<rect x="{x+w//2-2}" y="{y+10}" width="2" height="{h-20}" fill="#2a2160"/>'
        for k, wl in enumerate([60, 44, 52, 38]):
            out += f'<rect x="{x+w//2+10}" y="{y+14+k*16}" width="{wl}" height="6" fill="{CREAM}" opacity=".7" {"class=\"rew\"" if k == 1 else ""}/>'
        out += text("SYNCED", x + w // 2 + 10, y + h - 20, 2, TEAL, cls="upd")
    elif kind == "burn":  # Secret Manager: the secret is shown once, then dissolves
        dots = "".join(f'<rect class="bit" style="animation-delay:{(i*7%11)*.08:.2f}s" x="{x+18+i%12*10}" y="{y+22+i//12*10}" width="8" height="8" fill="{GOLD}"/>' for i in range(24))
        out += dots + text("VIEWED. GONE.", x + 18, y + 56, 2, CREAM) + text("24H MAX", x + 18, y + 76, 2, DIM)
    elif kind == "term":  # LogsMate: logs stream, one row is the anomaly, the AI says why
        for k in range(5):
            bad = k == 3
            out += f'<rect x="{x+12}" y="{y+12+k*12}" width="{[110,90,120,104,70][k]}" height="6" fill="{"#ff4d6d" if bad else LAV}" opacity="{1 if bad else .5}" {"class=\"bad\"" if bad else ""}/>'
        out += text("WHY: DISK FULL", x + 12, y + 76, 2, TEAL, cls="why")
    return out


def system_card(s, i):
    W, H = 490, 380
    acc = s["accent"]
    band_h = 150
    body = frame(W, H, PANEL) + f'<rect x="12" y="12" width="{W-24}" height="{band_h}" fill="#130f37"/>'
    body += stars(10, W - 20, band_h - 10, 2, keepout=[(20, 40, W - 20, 140)])
    # pipeline: icon nodes joined by traces, a packet runs along, nodes light as it passes
    xs = [36 + k * 84 for k in range(len(s["flow"]))]
    cy = 70
    sx, sw = 290, 176
    trace = f"M{xs[0]+44} {cy}H{sx}"
    body += f'<path d="{trace}" stroke="#2a2160" stroke-width="3" fill="none"/>'
    body += f'<path class="pk" d="{trace}" stroke="{acc}" stroke-width="3" fill="none" pathLength="100" stroke-dasharray="10 90"/>'
    for k, ((icon, label), x) in enumerate(zip(s["flow"], xs)):
        assert len(label) <= 6, label  # labels sit 84px apart
        body += (f'<g class="nd" style="animation-delay:{k*.6:.1f}s">'
                 f'<path fill="#1c1a48" d="M{x+4} {cy-22}h36v4h4v36h-4v4h-36v-4h-4v-36h4z"/>'
                 + sprite(ICONS[icon], 4, x + 6, cy - 16, {"#": acc}) + "</g>"
                 + text(label, x + 22, cy + 34, 2, LAV, anchor="middle"))
    body += screen(s["screen"], sx, 26, sw, 100, acc)
    # words: big title, one plain-English line, one detail line, then tags
    y = band_h + 30
    body += text(s["kicker"], 40, y, 2, acc)
    y += 22
    for line in wrap(s["title"], 17):
        body += text(line, 40, y, 4, CREAM); y += 34
    body += text(s["sub"], 40, y + 4, 3, acc, upper=False); y += 40
    lines = wrap(s["desc"], 22)
    assert len(lines) <= 2 and len(wrap(s["sub"], 22)) == 1, s["slug"]
    for line in lines:
        body += text(line, 40, y, 3, "#d9d0f5", upper=False); y += 30
    assert y <= H - 44, (s["slug"], y)
    body += f'<rect x="40" y="{H-46}" width="{W-80}" height="2" fill="#2a2160"/>'
    body += text(s["tags"], 40, H - 32, 2, DIM) + text(s["status"], W - 40, H - 32, 2, acc if ">" in s["status"] else DIM, anchor="end")
    assert text_w(s["tags"], 2) + text_w(s["status"], 2) < W - 100, s["slug"]
    css = (STAR_CSS
           + ".pk{animation:pk 3.6s linear infinite}@keyframes pk{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}"
           ".nd{animation:nd 3.6s ease-in-out infinite}@keyframes nd{0%,100%{opacity:.75}15%{opacity:1}}"
           ".ring{animation:ring 6s ease-out infinite}@keyframes ring{0%{stroke-dasharray:0 100}40%,100%{stroke-dasharray:78 100}}"
           ".beat{stroke-dasharray:140;animation:beat 2.4s linear infinite}@keyframes beat{from{stroke-dashoffset:140}to{stroke-dashoffset:0}}"
           ".chg{animation:chg 5s steps(1) infinite}@keyframes chg{0%,30%{fill:#9d8cf0}}"
           ".rew{transform-box:fill-box;animation:rew 5s ease-out infinite}@keyframes rew{0%,35%{transform:scaleX(.2);opacity:.2}60%,100%{transform:none}}"
           ".upd{animation:upd 5s steps(1) infinite}@keyframes upd{0%,55%{opacity:0}}"
           ".bit{animation:bit 6s ease-in infinite}@keyframes bit{0%,30%{opacity:1}55%,100%{opacity:0}}"
           ".bad{animation:bad 1.2s steps(1) infinite}@keyframes bad{50%{opacity:.4}}"
           ".why{animation:why 5s steps(1) infinite}@keyframes why{0%,30%{opacity:0}}")
    return svg(W, H, body, css, f'{s["title"].title()}: {s["sub"]} {s["desc"]}')


def worlds_head():
    W, H = 1000, 76
    return svg(W, H, frame(W, H, PANEL) + section_head("02", "OTHER WORLDS I'VE BUILT", W, 28), "", "Other worlds I've built")


# ---------- stack constellations ----------
# (label, x, y, where the label sits: a=above b=below l=left r=right)
CONST = [("THE MIND", GOLD, [("PYTHON", 80, 150, "b"), ("LLM AGENTS", 170, 90, "a"), ("RAG", 290, 140, "r"), ("MCP", 230, 240, "b"), ("PYTORCH", 100, 270, "b")]),
         ("THE HANDS", ROSE, [("TAILWIND", 420, 250, "b"), ("TYPESCRIPT", 420, 110, "a"), ("NEXT.JS", 590, 90, "a"), ("REACT", 520, 180, "r"), ("EXPO / RN", 560, 280, "b")]),
         ("THE ROOTS", TEAL, [("NODE", 720, 130, "a"), ("FASTAPI", 840, 100, "a"), ("POSTGRES", 900, 170, "l"), ("SUPABASE", 870, 270, "b"), ("MONGODB", 730, 250, "b")])]


def label_box(label, x, y, where, px=3):
    w, h = text_w(label, px), 7 * px
    return {"a": (x - w / 2, y - 16 - h), "b": (x - w / 2, y + 16), "l": (x - 16 - w, y - h / 2), "r": (x + 16, y - h / 2)}[where] + (w, h)


def seg_hits_box(p, q, box):
    bx, by, bw, bh = box
    for t in [i / 50 for i in range(51)]:
        x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
        if bx - 3 <= x <= bx + bw + 3 and by - 3 <= y <= by + bh + 3:
            return True
    return False


def stack():
    W, H, DY = 1000, 410, 30
    consts = [(n, c, [(l, x, y + DY, wh) for l, x, y, wh in pts]) for n, c, pts in CONST]
    boxes = [label_box(l, x, y, wh) for _, _, pts in consts for l, x, y, wh in pts]
    segs = [((a[1], a[2]), (b[1], b[2])) for _, _, pts in consts for a, b in zip(pts, pts[1:])]
    for bx in boxes:  # self-check: no label collides with a line, another label, or the frame
        assert not any(seg_hits_box(p, q, bx) for p, q in segs), bx
        assert 14 < bx[0] and bx[0] + bx[2] < W - 14 and 70 < bx[1] and bx[1] + bx[3] < H - 44, bx
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            assert not (a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]), (a, b)
    keep = [(b[0], b[1], b[0] + b[2], b[1] + b[3]) for b in boxes] + [(40, 20, 960, 60)]
    body = frame(W, H, PANEL) + stars(60, W, H - 50, 2, keepout=keep) + section_head("03", "THE SKY I BUILD WITH", W)
    for ci, (name, color, pts) in enumerate(consts):
        d = "M" + " L".join(f"{x} {y}" for _, x, y, _ in pts)
        body += (f'<path class="ln" style="animation-delay:{ci*1.5}s" d="{d}" pathLength="1" fill="none" stroke="{color}" '
                 f'stroke-width="1.5" stroke-dasharray="1" opacity=".6" shape-rendering="auto"/>')
        for si, (label, x, y, wh) in enumerate(pts):
            bx, by, _, _ = label_box(label, x, y, wh)
            body += (f'<g class="st" style="animation-delay:-{(ci*5+si)*.7:.1f}s">'
                     f'<circle cx="{x}" cy="{y}" r="10" fill="{color}" opacity=".18" shape-rendering="auto"/>'
                     f'<path fill="{CREAM}" d="M{x-1} {y-5}h3v11h-3zM{x-5} {y-1}h11v3h-11z"/>'
                     + text(label, bx, by, 3, color) + "</g>")
        cx = sum(x for _, x, _, _ in pts) / len(pts)
        body += text(name, cx, H - 36, 3, DIM, anchor="middle")
    css = (STAR_CSS + ".ln{animation:draw 16s ease-in-out infinite backwards}"
           "@keyframes draw{0%{stroke-dashoffset:1;opacity:0}15%{stroke-dashoffset:0;opacity:.6}85%{stroke-dashoffset:0;opacity:.6}100%{stroke-dashoffset:0;opacity:0}}"
           ".st{animation:glim 5s ease-in-out infinite}@keyframes glim{50%{opacity:.65}}")
    return svg(W, H, body, css, "Stack as constellations. The mind: Python, LLM agents, RAG, MCP, PyTorch. The hands: Tailwind, TypeScript, Next.js, React, Expo. The roots: Node, FastAPI, Postgres, Supabase, MongoDB")


# ---------- footer + link buttons ----------
def connect():
    """Fajr footer: Majrooh Sultanpuri's caravan sher, a free English rendering, and the invitation."""
    W, H, P = 1000, 280, 3
    sky = ('<defs><linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#26305f"/>'
           '<stop offset=".6" stop-color="#4b4683"/><stop offset=".88" stop-color="#8c7fb0"/><stop offset="1" stop-color="#e9d8c8"/></linearGradient></defs>')
    g = 90  # ground row, in 3px cells
    mosque, domes, _ = badshahi(262, g)
    left, _ = city(0, 205, g - 1, 1, 5)  # low, so the text stays clear
    right, _ = city(318, 334, g - 1, 3, 9)
    ground = {(x, y) for x in range(334) for y in range(g - 1, 94)}
    ur_right = 40 + max(URDU[k]["box"][2] - URDU[k]["box"][0] for k in ("caravan1", "caravan2")) * .026
    cta = "JOIN THE CARAVAN. LET'S CONNECT."
    assert 40 + text_w(cta, 3) < (262 - 50) * P, "invitation runs into the mosque"
    scene = (f'<rect width="{W}" height="{H}" fill="url(#f)"/>'
             + f'<circle class="sun" cx="{262*P}" cy="{H+15}" r="60" fill="#fff1d6" opacity=".5" shape-rendering="auto"/>'
             + f'<path fill="#2a1a4a" d="{cells_d(left | right | mosque | domes | ground, P)}"/>'
             + f'<g class="l1">{urdu("caravan1", ur_right, 50, 26, GOLD, "end")}</g>'
             + f'<g class="l2">{urdu("caravan2", ur_right, 100, 26, GOLD, "end")}</g>'
             + f'<g class="l3">{text("I SET OUT ALONE,", 40, 120, 3, CREAM)}{text("AND A CARAVAN GREW.", 40, 146, 3, CREAM)}'
             + text("- MAJROOH SULTANPURI", 40, 176, 2, "#cfc4f2") + "</g>"  # signs the sher, so it stays with it
             + f'<g class="l4">{text(cta, 40, 218, 3, "#ffffff")}</g>')
    css = (".sun{animation:sun 12s ease-in-out infinite}@keyframes sun{50%{transform:translateY(-12px);opacity:.75}}"
           ".l1,.l2,.l3,.l4{animation:in 2.4s ease-out both}.l2{animation-delay:1.2s}.l3{animation-delay:2.4s}.l4{animation-delay:3.4s}"
           "@keyframes in{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}")
    return svg(W, H, sky + clipped(W, H, scene), css,
               "Majrooh Sultanpuri: Main akela hi chala tha jaanib-e-manzil magar, log saath aate gaye aur karvaan banta gaya. I set out alone, and a caravan grew. Join the caravan. Let's connect.")


LINKS = ["LINKEDIN", "MEDIUM", "LEETCODE", "EMAIL"]


def button(label):
    W, H = text_w(label, 3) + 28, 46
    return svg(W, H, frame(W, H, NIGHT[3], "#4a3f8a") + text(label, 14, 12, 3, CREAM), "", label.title())


def main():
    OUT.mkdir(exist_ok=True)
    files = {"hero.svg": hero(), "beyond.svg": beyond(), "worlds.svg": worlds_head(), "stack.svg": stack(), "connect.svg": connect()}
    files |= {f"system-{x['slug']}.svg": system_card(x, i) for i, x in enumerate(SYSTEMS)}
    files |= {f"link-{l.lower()}.svg": button(l) for l in LINKS}
    for old in OUT.glob("*.svg"):  # drop art that is no longer generated
        if old.name not in files:
            old.unlink()
    for name, s in files.items():
        ET.fromstring(s)  # self-check: well-formed XML
        assert "http" not in s.replace("http://www.w3.org/2000/svg", ""), f"{name}: external ref"
        assert len(s) < 160_000, f"{name}: {len(s)} bytes"
        (OUT / name).write_text(s)
        print(f"{name:26} {len(s)/1024:6.1f} KB")
    assert runs({(0, 0), (1, 0), (3, 0)}) == [(0, 0, 2), (3, 0, 1)]
    assert all(len(r) == 5 for g in FONT.values() for r in g) and all(len(g) in (7, 9) for g in FONT.values())


if __name__ == "__main__":
    main()
