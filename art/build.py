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


def text(s, x, y, px, fill, cls="", anchor="start"):
    s = s.upper()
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


def heading(s, w, y=24):
    return text(s, w / 2, y, 3, DIM, anchor="middle")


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
    body |= {(x, y) for x in range(cx - 46, cx + 47) for y in range(ground - 6, ground)}  # plinth
    body |= {(x, y) for x in range(cx - 34, cx + 35) for y in range(ground - 20, ground - 6)}  # hall
    body |= {(x, y) for x in range(cx - 12, cx + 13) for y in range(ground - 34, ground - 6)}  # pishtaq
    for gx in (cx - 12, cx + 12):  # guldasta finials
        body |= {(gx, y) for y in range(ground - 37, ground - 34)}
    domes |= onion(cx, ground - 30, 9, drum=6) | onion(cx - 23, ground - 20, 6, drum=3) | onion(cx + 23, ground - 20, 6, drum=3)
    for mx, top, base, w in [(cx - 34, ground - 30, ground - 20, 3), (cx + 34, ground - 30, ground - 20, 3),
                             (cx - 46, ground - 50, ground - 6, 5), (cx + 46, ground - 50, ground - 6, 5)]:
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


# Side view, facing the laptop: t = screen-light rim on the face, r = moonlight rim on the back.
FIGURE = """
........cccc......
.......c####r.....
......t#####r.....
......t#####r.....
......t####r......
.......###r.......
......t####r......
.....t######r.....
....t########r....
SSSSSt########r...
SllSSt########r...
SSSSS.t#######r...
SlllS.t#######r...
SSSSS..t######r...
KKKKKKKt#######r..
...tt###########r.
..t##############r
"""


def hero():
    W, H, P = 1000, 440, 4
    G = 98  # rooftop row, in 4px cells
    defs = ('<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" class="s0"/><stop offset=".55" class="s1"/><stop offset="1" class="s2"/></linearGradient>'
            f'<radialGradient id="glow"><stop offset="0" stop-color="{TEAL}" stop-opacity=".5"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="moonglow"><stop offset="0" stop-color="{CREAM}" stop-opacity=".35"/><stop offset="1" stop-color="{CREAM}" stop-opacity="0"/></radialGradient></defs>')
    moon = {(x, y) for x in range(196, 215) for y in range(9, 28) if (x - 205) ** 2 + (y - 18) ** 2 <= 90} \
        - {(x, y) for x in range(196, 220) for y in range(5, 28) if (x - 209) ** 2 + (y - 15) ** 2 <= 72}
    mosque, domes, arches = badshahi(150, G - 6)
    tomb = {(x, y) for x in range(74, 84) for y in range(G - 13, G - 3)} | onion(79, G - 13, 3, drum=1)  # Iqbal's tomb, Hazuri Bagh
    left, lw = city(0, 70, G - 2, 10, 22)
    right, rw = city(188, 250, G - 2, 3, 9)
    roof = {(x, y) for x in range(250) for y in range(G, 110)} | {(x, G - 1) for x in range(250)} \
        | {(x, G - 2) for x in range(250) if x % 3 == 0} | {(x, G - 3) for x in range(250)}
    tank = sprite(".LLLL.\nTTTTTT\nTTTTTT\nTTTTTT\nTTTTTT", 5, 120, (G - 3) * P - 25, {"L": "#24204a", "T": "#16133a"})
    antenna = f'<path fill="#24204a" d="M163 {(G-3)*P-40}h2v40h-2zM151 {(G-3)*P-36}h26v2h-26zM155 {(G-3)*P-28}h18v2h-18z"/>'
    wins = "".join(f'<rect class="win{i%3}" x="{x*P}" y="{y*P}" width="{P}" height="{P}" fill="{GOLD}"/>' for i, (x, y) in enumerate(lw + rw))

    fx, fy, fp = 820, (G - 3) * P - 17 * 6, 6
    person = sprite(FIGURE, fp, fx, fy, {"#": INK, "c": "#cfc4f2", "r": "#8f86c4", "t": TEAL, "S": "#2f8f8a", "l": "#d8fff9", "K": "#3a4a6a"})
    chai = sprite("hc\ncc\ncc", 4, fx - 22, (G - 3) * P - 12, {"h": CREAM, "c": "#c98a4a"})
    steam = "".join(f'<rect class="steam" x="{fx-20+i*4}" y="{(G-3)*P-20}" width="3" height="3" fill="{CREAM}" style="animation-delay:{i*1.2}s"/>' for i in range(2))
    spool = sprite(".r.\nrRr\n.r.", 4, fx + 112, (G - 3) * P - 12, {"r": ROSE, "R": CREAM})

    keep = [(40, 40, 730, 100), (40, 104, 400, 165), (770, 20, 880, 130)]
    scene = (f'<rect width="{W}" height="{H}" fill="url(#sky)"/>'
             + f'<g class="night">{stars(80, W, 250, keepout=keep)}</g>'
             + f'<g class="moon"><circle cx="{205*P}" cy="{18*P}" r="70" fill="url(#moonglow)" shape-rendering="auto"/><path fill="{CREAM}" d="{cells_d(moon, P)}"/></g>'
             + kite(630, 130, ROSE, "#8a2b5a", "k1", 0, (fx + 118, (G - 3) * P - 10))
             + kite(800, 170, TEAL, "#1f6f6a", "k2", -2, (1000, 300))
             + kite(110, 190, GOLD, "#a2622a", "k1", -4, (0, 330))
             + "".join(lantern(x, y, d, dl) for x, y, d, dl in [(300, 330, 22, 0), (470, 340, 26, 8), (960, 330, 24, 4), (40, 340, 28, 14), (690, 345, 25, 18)])
             + f'<path fill="#1a1440" d="{cells_d(left | right, P)}"/><g class="dim">{wins}</g>'
             + f'<path fill="#4a2232" d="{cells_d(tomb, P)}"/>'
             + f'<path fill="#ffb86b" opacity=".6" class="arch" d="{cells_d(arches, P)}"/>'
             + f'<path fill="#130f33" d="{cells_d(mosque, P)}"/>'
             + f'<path fill="#3a3270" d="{cells_d(domes, P)}"/><path fill="{CREAM}" opacity=".5" d="{cells_d(rim(domes), P)}"/>'
             + f'<path fill="{INK}" d="{cells_d(roof, P)}"/>' + tank + antenna
             + f'<circle class="screen" cx="{fx+15}" cy="{fy+66}" r="40" fill="url(#glow)" shape-rendering="auto"/>'
             + person + chai + steam + spool
             + f'<rect class="cur" x="{fx+18}" y="{fy+72}" width="4" height="5" fill="#ffffff"/>'
             + text("ZEESHAN HAMID", 48, 46, 6, CREAM)
             + urdu("name", 48 + text_w("ZEESHAN HAMID", 6) + 26, 80, 43, GOLD)
             + text("AI ENGINEER · LAHORE", 50, 110, 3, TEAL)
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
           ".screen{animation:scr 6s ease-in-out infinite}@keyframes scr{50%{opacity:.7}}"
           ".cur{animation:cur 1.1s steps(1) infinite}@keyframes cur{50%{opacity:0}}"
           ".steam{animation:steam 3.6s linear infinite}@keyframes steam{0%{opacity:0;transform:translate(0,0)}30%{opacity:.7}100%{opacity:0;transform:translate(3px,-22px)}}")
    return svg(W, H, defs + clipped(W, H, scene), css,
               "Pixel art: Zeeshan Hamid on a Lahore rooftop at night with a laptop and chai, Badshahi Mosque and Iqbal's tomb behind, kites and lanterns, the sky turning to fajr")


# ---------- soul: Iqbal couplet over khatam stars ----------
def star8(cx, cy, r):
    """8-point khatam (two overlapping squares): inner radius r*cos(45)/cos(22.5)."""
    pts = []
    for i in range(16):
        a = math.pi / 8 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * .7654
        pts.append(f"{cx + rr*math.cos(a):.1f},{cy + rr*math.sin(a):.1f}")
    return " ".join(pts)


def soul():
    W, H = 1000, 410
    tile = (f'<defs><pattern id="girih" width="60" height="60" patternUnits="userSpaceOnUse">'
            f'<polygon points="{star8(30, 30, 30)}" fill="none" stroke="{GOLD}" stroke-width="1"/></pattern></defs>')
    rosette = "".join(f'<polygon points="{star8(0, 0, r)}" fill="none" stroke="{c}" stroke-width="{sw}" opacity="{o}"/>'
                      for r, c, sw, o in [(120, GOLD, 2, .9), (96, ROSE, 1.5, .7), (70, GOLD, 1, .6), (44, TEAL, 1.5, .8), (20, CREAM, 2, 1)])
    cx = 650
    body = (tile + frame(W, H, NIGHT[0])
            + f'<rect x="12" y="12" width="{W-24}" height="{H-24}" fill="url(#girih)" opacity=".14" shape-rendering="auto"/>'
            + f'<g transform="translate(165 205)" shape-rendering="auto"><g class="rot">{rosette}</g>'
            + f'<g class="rot2a"><g class="rot2b">{rosette}</g></g></g>'
            + stars(18, 300, H - 20, 2)
            + heading("WHAT I WRITE UNDER", 2 * cx, 30)
            + f'<g class="l1">{urdu("line1", cx, 132, 33, CREAM, "middle")}</g>'
            + f'<g class="l2">{urdu("line2", cx, 212, 33, GOLD, "middle")}</g>'
            + f'<g class="l3">{text("SITAARON SE AAGE JAHAAN AUR BHI HAIN", cx, 248, 3, TEAL, anchor="middle")}'
            + text("ABHI ISHQ KE IMTIHAAN AUR BHI HAIN", cx, 276, 3, TEAL, anchor="middle") + "</g>"
            + f'<g class="l4">{text("BEYOND THE STARS LIE OTHER WORLDS,", cx, 314, 3, "#cfc4f2", anchor="middle")}'
            + text("LOVE HAS MORE TRIALS STILL TO COME.", cx, 342, 3, "#cfc4f2", anchor="middle")
            + text("- ALLAMA IQBAL, BAL-E-JIBRIL (1935)", cx, 378, 2, DIM, anchor="middle") + "</g>")
    css = (STAR_CSS
           + ".rot{animation:rot 90s linear infinite}.rot2a{opacity:.35;animation:rot 60s linear infinite reverse}"
           ".rot2b{animation:br 10s ease-in-out infinite}"
           "@keyframes rot{to{transform:rotate(360deg)}}@keyframes br{50%{transform:scale(1.08)}}"
           ".l1,.l2,.l3,.l4{animation:in 2.4s ease-out both}.l2{animation-delay:1.6s}.l3{animation-delay:3.2s}.l4{animation-delay:4.4s}"
           "@keyframes in{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}")
    return svg(W, H, body, css, "Allama Iqbal: Sitaron se aage jahan aur bhi hain, abhi ishq ke imtihan aur bhi hain")


# ---------- lexicon ----------
WORDS = [("ihsan", "IHSAN", "GRACE"), ("manzil", "MANZIL", "GOAL"), ("mehfil", "MEHFIL", "CIRCLE"),
         ("noor", "NOOR", "LIGHT"), ("fankaar", "FANKAAR", "ARTIST"), ("wapsi", "WAPSI", "RETURN"), ("sujood", "SUJOOD", "BOWING")]


def lexicon():
    W, H = 1000, 250
    col = (W - 40) / len(WORDS)
    body = frame(W, H, NIGHT[1]) + heading("THE WORDS I NAME MY WORK AFTER", W)
    for i, (k, roman, meaning) in enumerate(WORDS):  # Urdu reads right-to-left, so the first word sits at the right
        cx = W - 20 - col * (i + .5)
        assert text_w(roman, 3) < col - 8 and text_w(meaning, 3) < col - 8, roman
        body += (f'<g class="w" style="animation-delay:{i*2}s">'
                 f'<polygon points="{star8(cx, 66, 9)}" fill="{GOLD}" shape-rendering="auto"/>'
                 + urdu(k, cx, 142, 44, CREAM, "middle")
                 + text(roman, cx, 176, 3, GOLD, anchor="middle")
                 + text(meaning, cx, 208, 3, TEAL, anchor="middle") + "</g>")
    css = ".w{animation:w 14s ease-in-out infinite both}@keyframes w{0%,20%,100%{opacity:.55}6%,12%{opacity:1}}"
    return svg(W, H, body, css, "Urdu words: ihsan (grace, excellence), manzil (goal), mehfil (gathering), noor (light), fankaar (artist), wapsi (return), sujood (prostration)")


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
    W, H = 1000, 380
    boxes = [label_box(l, x, y, wh) for _, _, pts in CONST for l, x, y, wh in pts]
    segs = [((a[1], a[2]), (b[1], b[2])) for _, _, pts in CONST for a, b in zip(pts, pts[1:])]
    for bx in boxes:  # self-check: no label collides with a line, another label, or the frame
        assert not any(seg_hits_box(p, q, bx) for p, q in segs), bx
        assert 14 < bx[0] and bx[0] + bx[2] < W - 14 and 46 < bx[1] and bx[1] + bx[3] < H - 44, bx
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            assert not (a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]), (a, b)
    keep = [(b[0], b[1], b[0] + b[2], b[1] + b[3]) for b in boxes] + [(200, 20, 800, 46)]
    body = frame(W, H, NIGHT[2]) + stars(60, W, H - 50, 2, keepout=keep) + heading("WHAT I BUILD WITH, DRAWN AS SKY", W)
    for ci, (name, color, pts) in enumerate(CONST):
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


# ---------- project cards ----------
CARDS = [
    ("mahfil", "MAHFIL", "AI CULTURAL EVENTS PLATFORM WITH A GPT-4O CHATBOT", ROSE, "LIVE >"),
    ("wapsi", "WAPSI", "THE FASTEST WAY BACK HOME FOR A LOST PET", TEAL, "LIVE >"),
    ("voice-todo", "VOICE TODO", "SPEAK YOUR DAY. AI AGENTS MAKE THE LISTS", GOLD, "SOURCE >"),
    ("secret-manager", "SECRET MANAGER", "ONE-TIME SECRETS, ENCRYPTED IN YOUR BROWSER", "#9d8cf0", "SOURCE >"),
    ("sujoodly", "SUJOODLY", "A GENTLE PRAYER COMPANION FOR IOS & ANDROID", GOLD, "IN THE WORKSHOP"),
    ("manzil", "MANZIL", "AN AI CO-PILOT FOR UNIVERSITY ADMISSIONS", TEAL, "IN THE WORKSHOP"),
    ("repo-intel", "REPO INTELLIGENCE", "LIVING DOCS FOR CODE, LOCAL-FIRST. VS CODE + CLI", "#9d8cf0", "IN THE WORKSHOP"),
    ("apsis", "APSIS", "MY HEALTH ORBIT, WITH A CLAUDE MCP CONNECTOR", ROSE, "IN THE WORKSHOP"),
]

# Mughal jharoka: canopy, chhajja eave, pointed-arch opening (o), balcony rail.
JHAROKA = """
......##......
....######....
CCCCCCCCCCCCCC
.#####oo#####.
.####oooo####.
.###oooooo###.
.##oooooooo##.
.##oooooooo##.
.##oooooooo##.
.##oooooooo##.
.##oooooooo##.
CCCCCCCCCCCCCC
.#..#....#..#.
CCCCCCCCCCCCCC
"""


def card(title, desc, accent, tag, i):
    W, H, px, ox, oy = 490, 200, 6, 24, 58
    lines = wrap(desc, 18)
    assert len(lines) <= 3 and text_w(title, 3) < W - 140, title
    opening = {(x, y) for y, row in enumerate(JHAROKA.strip().splitlines()) for x, ch in enumerate(row) if ch == "o"}
    body = (frame(W, H, NIGHT[3])
            + f'<path class="fl" fill="{accent}" opacity=".16" d="{cells_d(opening, px, ox, oy)}"/>'
            + f'<g opacity=".75">{sprite(JHAROKA, px, ox, oy, {"#": accent})}</g>'
            + sprite(JHAROKA, px, ox, oy, {"C": CREAM})
            + f'<g class="sw">{sprite(LANTERN, 5, ox + 7 * px - 7.5, oy + 4 * px, LAMP_PAL)}</g>'
            + text(title, 128, 30, 3, CREAM))
    for li, line in enumerate(lines):
        body += text(line, 128, 70 + li * 28, 3, "#c4b9e6")
    body += text(tag, 128, 162, 3, DIM if "WORKSHOP" in tag else accent)
    css = (f".fl{{animation:fl 6s ease-in-out infinite;animation-delay:-{i*.8:.1f}s}}@keyframes fl{{50%{{opacity:.28}}}}"
           ".sw{transform-box:fill-box;transform-origin:50% 0;animation:sw 5s ease-in-out infinite}"
           "@keyframes sw{0%,100%{transform:rotate(-4deg)}50%{transform:rotate(4deg)}}")
    return svg(W, H, body, css, f"{title.title()}: {desc.capitalize()}")


# ---------- footer + link buttons ----------
def connect():
    W, H, P = 1000, 200, 3
    sky = ('<defs><linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a3a6e"/>'
           '<stop offset=".6" stop-color="#8c7fb0"/><stop offset="1" stop-color="#e9d8c8"/></linearGradient></defs>')
    g = 64
    mosque, domes, _ = badshahi(235, g)
    left, _ = city(0, 180, g - 1, 3, 9)
    right, _ = city(290, 334, g - 1, 3, 9)
    ground = {(x, y) for x in range(334) for y in range(g - 1, 67)}
    scene = (f'<rect width="{W}" height="{H}" fill="url(#f)"/>'
             + f'<circle class="sun" cx="{235*P}" cy="215" r="60" fill="#fff1d6" opacity=".5" shape-rendering="auto"/>'
             + f'<path fill="#2a1a4a" d="{cells_d(left | right | mosque | domes | ground, P)}"/>'
             + text("COME SIT IN THE MEHFIL", 40, 34, 3, "#ffffff")
             + urdu("mehfil", 40 + text_w("COME SIT IN THE MEHFIL", 3) + 18, 62, 36, GOLD)
             + text("THE DOOR IS ALWAYS OPEN.", 40, 74, 3, "#efe4ff"))
    css = ".sun{animation:sun 12s ease-in-out infinite}@keyframes sun{50%{transform:translateY(-12px);opacity:.75}}"
    return svg(W, H, sky + clipped(W, H, scene), css, "Fajr over Lahore: come sit in the mehfil")


LINKS = ["PORTFOLIO", "LINKEDIN", "MEDIUM", "LEETCODE", "EMAIL"]


def button(label):
    W, H = text_w(label, 3) + 28, 46
    return svg(W, H, frame(W, H, NIGHT[3], "#4a3f8a") + text(label, 14, 12, 3, CREAM), "", label.title())


def main():
    OUT.mkdir(exist_ok=True)
    files = {"hero.svg": hero(), "soul.svg": soul(), "lexicon.svg": lexicon(), "stack.svg": stack(), "connect.svg": connect()}
    files |= {f"card-{slug}.svg": card(t, d, a, g, i) for i, (slug, t, d, a, g) in enumerate(CARDS)}
    files |= {f"link-{l.lower()}.svg": button(l) for l in LINKS}
    for name, s in files.items():
        ET.fromstring(s)  # self-check: well-formed XML
        assert "http" not in s.replace("http://www.w3.org/2000/svg", ""), f"{name}: external ref"
        assert len(s) < 160_000, f"{name}: {len(s)} bytes"
        (OUT / name).write_text(s)
        print(f"{name:26} {len(s)/1024:6.1f} KB")
    assert runs({(0, 0), (1, 0), (3, 0)}) == [(0, 0, 2), (3, 0, 1)]
    assert all(len(r) == 5 for g in FONT.values() for r in g) and all(len(g) == 7 for g in FONT.values())


if __name__ == "__main__":
    main()
