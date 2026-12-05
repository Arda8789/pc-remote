#!/usr/bin/env python3
"""TactPad tema oluşturucu: web/themes.css dosyasını üretir.

Tüm desenler (ağ, HUD, çatlak, şimşek, rün, şehir silüeti, ışıltı...) burada SVG olarak
çizilir ve CSS'e gömülür. Resmi logo / telifli görsel kullanılmaz; her tema karakterin renk
ve motif dünyasından özgün olarak tasarlanmıştır.

Çalıştırma:  python3 tools/build_themes.py
"""
import math
import random
from pathlib import Path
from urllib.parse import quote

OUT = Path(__file__).resolve().parent.parent / "web" / "themes.css"


def svg(body: str, vb: str, extra: str = "") -> str:
    s = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='{vb}' {extra}>{body}</svg>"
    return 'url("data:image/svg+xml,' + quote(s, safe=" =:/'(),.-") + '")'


NOISE = svg("<filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/>"
            "<feColorMatrix values='0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 .55 0'/></filter>"
            "<rect width='100%' height='100%' filter='url(#n)'/>", "0 0 160 160")

# ------------------------------------------------------------------ örümcek ağı

def web_corner(color: str, w: float = 2.0, op: float = .55, dx: float = 0, dy: float = 0) -> str:
    n, R = 9, 560
    angs = [i * (math.pi / 2) / (n - 1) for i in range(n)]
    p = []
    for a in angs:
        p.append(f"M0 0L{R*math.cos(a):.1f} {R*math.sin(a):.1f}")
    for r in (55, 110, 175, 250, 335, 430, 530):
        d = ""
        for i in range(n - 1):
            a0, a1 = angs[i], angs[i + 1]
            am = (a0 + a1) / 2
            x0, y0 = r * math.cos(a0), r * math.sin(a0)
            x1, y1 = r * math.cos(a1), r * math.sin(a1)
            cx, cy = r * .8 * math.cos(am), r * .8 * math.sin(am)
            d += (f"M{x0:.1f} {y0:.1f}" if i == 0 else "") + f"Q{cx:.1f} {cy:.1f} {x1:.1f} {y1:.1f}"
        p.append(d)
    return svg(f"<path transform='translate({dx} {dy})' d='{''.join(p)}' fill='none' stroke='{color}' stroke-width='{w}' stroke-opacity='{op}' stroke-linecap='round'/>",
               "0 0 400 400")


def web_circle(color: str, w: float = 1.2, op: float = .7) -> str:
    n = 12
    p = []
    for i in range(n):
        a = i * 2 * math.pi / n
        p.append(f"M0 0L{60*math.cos(a):.1f} {60*math.sin(a):.1f}")
    for r in (10, 19, 28, 37, 46):
        d = ""
        for i in range(n):
            a0, a1 = i * 2 * math.pi / n, (i + 1) * 2 * math.pi / n
            am = (a0 + a1) / 2
            x0, y0 = r * math.cos(a0), r * math.sin(a0)
            x1, y1 = r * math.cos(a1), r * math.sin(a1)
            d += (f"M{x0:.1f} {y0:.1f}" if i == 0 else "") + f"Q{r*.84*math.cos(am):.1f} {r*.84*math.sin(am):.1f} {x1:.1f} {y1:.1f}"
        p.append(d)
    return svg(f"<path d='{''.join(p)}' fill='none' stroke='{color}' stroke-width='{w}' stroke-opacity='{op}'/>", "-50 -50 100 100")

# ------------------------------------------------------------------ Iron HUD

def iron_hud() -> str:
    c = "#6fe9ff"
    b = []
    cx, cy = 400, 200
    b.append(f"<circle cx='{cx}' cy='{cy}' r='150' fill='none' stroke='{c}' stroke-opacity='.16' stroke-width='1.5' stroke-dasharray='60 10 4 10'/>")
    b.append(f"<circle cx='{cx}' cy='{cy}' r='178' fill='none' stroke='{c}' stroke-opacity='.10' stroke-width='6' stroke-dasharray='2 6'/>")
    b.append(f"<circle cx='{cx}' cy='{cy}' r='120' fill='none' stroke='{c}' stroke-opacity='.08' stroke-width='1'/>")
    t = ""
    for i in range(72):
        a = i * 5 * math.pi / 180
        r0, r1 = (192, 204) if i % 6 == 0 else (196, 201)
        t += f"M{cx+r0*math.cos(a):.1f} {cy+r0*math.sin(a):.1f}L{cx+r1*math.cos(a):.1f} {cy+r1*math.sin(a):.1f}"
    b.append(f"<path d='{t}' stroke='{c}' stroke-opacity='.22' stroke-width='1.4'/>")
    for a0, a1 in ((200, 250), (290, 330), (20, 70), (110, 150)):
        r = 222
        x0, y0 = cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))
        x1, y1 = cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1))
        b.append(f"<path d='M{x0:.1f} {y0:.1f}A{r} {r} 0 0 1 {x1:.1f} {y1:.1f}' fill='none' stroke='{c}' stroke-opacity='.25' stroke-width='3'/>")
    # köşe çerçeveleri
    for (x, y, sx, sy) in ((18, 18, 1, 1), (782, 18, -1, 1), (18, 382, 1, -1), (782, 382, -1, -1)):
        b.append(f"<path d='M{x} {y+sy*34}V{y}H{x+sx*34}' fill='none' stroke='{c}' stroke-opacity='.35' stroke-width='2'/>")
    # veri çizgileri
    random.seed(7)
    for i in range(7):
        y = 70 + i * 9
        w = random.randint(30, 110)
        b.append(f"<rect x='40' y='{y}' width='{w}' height='2.5' fill='{c}' fill-opacity='.18'/>")
        b.append(f"<rect x='{760-w}' y='{y+180}' width='{w}' height='2.5' fill='{c}' fill-opacity='.18'/>")
    # nişangah
    b.append(f"<path d='M{cx-250} {cy}H{cx-215}M{cx+215} {cy}H{cx+250}M{cx} {cy-250}V{cy-215}' stroke='{c}' stroke-opacity='.3' stroke-width='1.5'/>")
    return svg("".join(b), "0 0 800 400", "preserveAspectRatio='xMidYMid slice'")


HEX = svg("<path d='M14 0l14 8.08v16.17L14 32.33 0 24.25V8.08zM14 32.33v16.17' fill='none' stroke='#6fe9ff' stroke-opacity='.07' stroke-width='1'/>",
          "0 0 28 48.5")

# ------------------------------------------------------------------ Hulk çatlakları

def cracks(dark_op=.75, glow_op=.45, w=5, gw=1.3, n=9) -> str:
    random.seed(11)
    paths = []
    for _ in range(n):
        x, y = random.uniform(0, 800), random.uniform(0, 400)
        a = random.uniform(0, 2 * math.pi)
        pts = [(x, y)]
        for _ in range(random.randint(6, 11)):
            a += random.uniform(-.8, .8)
            L = random.uniform(18, 46)
            x += L * math.cos(a); y += L * math.sin(a)
            pts.append((x, y))
            if random.random() < .3:  # dal
                bx, by, ba = x, y, a + random.choice((-1, 1)) * random.uniform(.6, 1.2)
                br = [(bx, by)]
                for _ in range(random.randint(2, 4)):
                    ba += random.uniform(-.5, .5); L2 = random.uniform(12, 28)
                    bx += L2 * math.cos(ba); by += L2 * math.sin(ba); br.append((bx, by))
                paths.append(br)
        paths.append(pts)
    d = "".join("M" + "L".join(f"{px:.0f} {py:.0f}" for px, py in p) for p in paths)
    body = (f"<path d='{d}' fill='none' stroke='#020402' stroke-opacity='{dark_op}' stroke-width='{w}' stroke-linejoin='round'/>"
            f"<path d='{d}' fill='none' stroke='#9dff4a' stroke-opacity='{glow_op}' stroke-width='{gw}' stroke-linejoin='round'/>")
    return svg(body, "0 0 800 400", "preserveAspectRatio='xMidYMid slice'")


def gamma_dots(n=70, op=.7, rmax=2.6) -> str:
    random.seed(5)
    b = "".join(f"<circle cx='{random.uniform(0,800):.0f}' cy='{random.uniform(0,400):.0f}' r='{random.uniform(.6,rmax):.1f}' fill='#b6ff5a' fill-opacity='{random.uniform(.15,op):.2f}'/>" for _ in range(n))
    return svg(b, "0 0 800 400", "preserveAspectRatio='xMidYMid slice'")

# ------------------------------------------------------------------ Thor

def lightning(halo=.9, core=1.0, cw=2.2, hw=9) -> str:
    random.seed(3)

    def bolt(x, y, a, n, L):
        pts = [(x, y)]
        for _ in range(n):
            a2 = a + random.uniform(-.55, .55)
            x += L * math.cos(a2) * random.uniform(.6, 1.3); y += L * math.sin(a2) * random.uniform(.6, 1.3)
            pts.append((x, y))
        return pts
    main = bolt(590, -10, math.pi / 2 + .25, 9, 34)
    branches = [bolt(*main[3], math.pi / 2 + .9, 4, 26), bolt(*main[5], math.pi / 2 - .4, 3, 24), bolt(*main[6], math.pi / 2 + .6, 3, 20)]
    other = bolt(150, -10, math.pi / 2 - .2, 6, 30)
    allp = [main] + branches + [other]
    d = "".join("M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in p) for p in allp)
    body = ("<filter id='g' x='-50%' y='-50%' width='200%' height='200%'><feGaussianBlur stdDeviation='5'/></filter>"
            f"<path d='{d}' fill='none' stroke='#9fd4ff' stroke-width='{hw}' filter='url(#g)' stroke-opacity='{halo}'/>"
            f"<path d='{d}' fill='none' stroke='#eef8ff' stroke-width='{cw}' stroke-opacity='{core}' stroke-linejoin='round'/>")
    return svg(body, "0 0 800 400", "preserveAspectRatio='xMidYMid slice'")


RUNES = [  # 10x16 kutuda çizgi parçaları
    "M2 0V16M2 3L8 0M2 8L8 4",          # fehu
    "M2 16V0L8 6V16",                    # uruz
    "M2 0V16M2 4L7 8L2 12",              # thurisaz
    "M2 16V0L7 4L2 8L8 16",              # raido
    "M5 16V0M5 7L1 2M5 7L9 2",           # algiz
    "M5 16V0M1 4L5 0L9 4",               # tiwaz
    "M5 0L9 6L5 12L1 6ZM1 16L5 12L9 16", # othala
    "M2 16V0L8 8V16M8 0L2 8",            # mannaz
]


def rune_band(col='#9fd4ff', op=.28) -> str:
    b = ""
    for i in range(24):
        r = RUNES[i % len(RUNES)]
        b += f"<path transform='translate({20+i*33} 4)' d='{r}' fill='none' stroke='{col}' stroke-width='1.3' stroke-linecap='round' stroke-linejoin='round'/>"
    return svg(f"<g stroke-opacity='{op}'>{b}</g>", "0 0 800 24", "preserveAspectRatio='xMidYMax meet'")


def rune_ring(col='#cfe8ff', op=.8) -> str:
    b = ""
    for i in range(8):
        a = i * 45
        b += f"<g transform='rotate({a}) translate(-4 -48) scale(.5)'><path d='{RUNES[i]}' fill='none' stroke='{col}' stroke-width='1.8' stroke-linecap='round'/></g>"
    return svg(f"<circle r='44' fill='none' stroke='{col}' stroke-opacity='{op*.5}' stroke-width='.6'/><circle r='49' fill='none' stroke='{col}' stroke-opacity='{op*.5}' stroke-width='.6'/><g stroke-opacity='{op}'>{b}</g>", "-50 -50 100 100")

# ------------------------------------------------------------------ Gotham

def skyline(back='#161a28', front='#0b0d14', win=.55) -> str:
    random.seed(21)
    b = []
    for layer, (col, hmin, hmax, wop) in enumerate(((back, 60, 150, win * .45), (front, 30, 115, win))):
        x = -10
        while x < 810:
            w = random.randint(22, 56); h = random.randint(hmin, hmax); y = 200 - h
            top = random.random()
            if top < .2:   # sivri kule
                b.append(f"<path d='M{x} 200V{y}L{x+w/2:.0f} {y-random.randint(18,40)}L{x+w} {y}V200Z' fill='{col}'/>")
            elif top < .35:  # basamaklı
                b.append(f"<path d='M{x} 200V{y}H{x+6}V{y-10}H{x+w-6}V{y}H{x+w}V200Z' fill='{col}'/>")
            elif top < .45:  # anten
                b.append(f"<rect x='{x}' y='{y}' width='{w}' height='{h}' fill='{col}'/><rect x='{x+w//2-1}' y='{y-26}' width='2' height='26' fill='{col}'/>")
            else:
                b.append(f"<rect x='{x}' y='{y}' width='{w}' height='{h}' fill='{col}'/>")
            for wy in range(y + 8, 196, 9):
                for wx in range(x + 4, x + w - 4, 7):
                    if random.random() < .07:
                        b.append(f"<rect x='{wx}' y='{wy}' width='3' height='4' fill='#ffcf7a' fill-opacity='{wop*random.uniform(.4,1):.2f}'/>")
            x += w + random.randint(-4, 3)
    return svg("".join(b), "0 0 800 200", "preserveAspectRatio='xMidYMax slice'")


BAT = "M0 0c4-5 9-5 12-1 1-3 3-4 4-2 1-2 3-1 4 2 3-4 8-4 12 1-5-1-8 1-9 4-2-2-5-2-6 1-1-3-4-3-6-1-1-3-4-5-11-4z"


def bats() -> str:
    random.seed(9)
    b = "".join(f"<path transform='translate({random.uniform(110,330):.0f} {random.uniform(70,150):.0f}) scale({random.uniform(.35,.8):.2f})' d='{BAT}' fill='#05060a'/>" for _ in range(7))
    return svg(b, "0 0 800 400", "preserveAspectRatio='xMidYMid slice'")

# ------------------------------------------------------------------ Barbie


def sparkles(n=46, smax=1.1, op=.95) -> str:
    random.seed(4)
    star = "M0-10C1-2 2-1 10 0 2 1 1 2 0 10-1 2-2 1-10 0-2-1-1-2 0-10Z"
    b = "".join(f"<path transform='translate({random.uniform(0,800):.0f} {random.uniform(0,400):.0f}) scale({random.uniform(.15,smax):.2f})' d='{star}' fill='#fff' fill-opacity='{random.uniform(.25,op):.2f}'/>" for _ in range(n))
    return svg(b, "0 0 800 400", "preserveAspectRatio='xMidYMid slice'")


HEART = svg("<path d='M15 25s-9-5.6-9-11.2A5 5 0 0115 11a5 5 0 019 2.8C24 19.4 15 25 15 25z' fill='#fff' fill-opacity='.10'/>", "0 0 30 30")

# ------------------------------------------------------------------ TactPad

def tactpad_lines() -> str:
    body = ("<defs><linearGradient id='g' x1='0' x2='1'><stop offset='0' stop-color='#3fd7ff'/><stop offset='1' stop-color='#b46bff'/></linearGradient></defs>"
            "<g fill='none' stroke='url(#g)' stroke-linecap='round'>"
            "<path d='M-40 330A380 380 0 0 1 300 -40' stroke-width='1.2' stroke-opacity='.35'/>"
            "<path d='M-40 380A430 430 0 0 1 350 -40' stroke-width='.8' stroke-opacity='.2' stroke-dasharray='3 9'/>"
            "<path d='M840 70A380 380 0 0 1 500 440' stroke-width='1.2' stroke-opacity='.35'/>"
            "<path d='M840 20A430 430 0 0 1 450 440' stroke-width='.8' stroke-opacity='.2' stroke-dasharray='3 9'/>"
            "</g><g fill='#7fd8ff'><circle cx='118' cy='92' r='2.2' fill-opacity='.7'/><circle cx='682' cy='308' r='2.2' fill-opacity='.7'/>"
            "<circle cx='230' cy='12' r='1.6' fill-opacity='.5'/><circle cx='570' cy='388' r='1.6' fill-opacity='.5'/></g>")
    return svg(body, "0 0 800 400", "preserveAspectRatio='xMidYMid slice'")


VEINS = svg("<path d='M-30 10q12-8 20 2t22-4M-20-20q10 6 4 16t10 22M8-34q-4 14 8 20' fill='none' stroke='#1d4a0b' stroke-opacity='.55' stroke-width='2.2' stroke-linecap='round'/>", "-50 -50 100 100")


# ------------------------------------------------------------------ MALZEMELER

def grain(op=.06, light=True, freq=.9, tile=140):
    c = "1" if light else "0"
    return svg(f"<filter id='g'><feTurbulence type='fractalNoise' baseFrequency='{freq}' numOctaves='2' stitchTiles='stitch'/>"
               f"<feColorMatrix values='0 0 0 0 {c} 0 0 0 0 {c} 0 0 0 0 {c} {op*2.4:.3f} 0 0 0 {-op*.7:.3f}'/></filter>"
               "<rect width='100%' height='100%' filter='url(#g)'/>", f"0 0 {tile} {tile}") + f" 0 0/{tile}px {tile}px"


def brushed(op=.10, tile=260):
    return svg(f"<filter id='b'><feTurbulence type='fractalNoise' baseFrequency='0.003 0.9' numOctaves='2' stitchTiles='stitch'/>"
               f"<feColorMatrix values='0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 {op*3:.3f} 0 0 0 {-op*1.15:.3f}'/></filter>"
               "<rect width='100%' height='100%' filter='url(#b)'/>", f"0 0 {tile} {tile}", "preserveAspectRatio='none'") + f" 0 0/{tile}px {tile/3:.0f}px"


def glitter(op=.9, tile=180, col="#fff"):
    return svg(f"<filter id='s'><feTurbulence type='turbulence' baseFrequency='.75' numOctaves='1' seed='4' stitchTiles='stitch'/>"
               f"<feColorMatrix values='0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 1 0 0 0 0'/>"
               f"<feComponentTransfer><feFuncA type='discrete' tableValues='0 0 0 0 0 0 0 0 0 0 0 {op}'/></feComponentTransfer></filter>"
               f"<rect width='100%' height='100%' filter='url(#s)' fill='{col}'/>", f"0 0 {tile} {tile}") + f" 0 0/{tile}px {tile}px"


def carbon(k=.5, a="#121316", b="#1b1c20", c="#16171b", d="#18191d", e="#141518", f="#1e1f24"):
    s = lambda v: f"{v*k:g}px"
    S = f"{s(20)} {s(20)}"
    return ",".join([
        f"linear-gradient(27deg,{a} {s(5)},transparent {s(5)}) 0 {s(5)}/{S}",
        f"linear-gradient(207deg,{a} {s(5)},transparent {s(5)}) {s(10)} 0/{S}",
        f"linear-gradient(27deg,{b} {s(5)},transparent {s(5)}) 0 {s(10)}/{S}",
        f"linear-gradient(207deg,{b} {s(5)},transparent {s(5)}) {s(10)} {s(5)}/{S}",
        f"linear-gradient(90deg,{c} {s(10)},transparent {s(10)}) 0 0/{S}",
        f"linear-gradient({d} 25%,{e} 25%,{e} 50%,transparent 50%,transparent 75%,{f} 75%,{f}) 0 0/{S}"])


def hexmicro(col="#000", op=.35, w=1.2):
    return svg(f"<path d='M14 0l14 8.08v16.17L14 32.33 0 24.25V8.08zM14 32.33v16.17' fill='none' stroke='{col}' stroke-opacity='{op}' stroke-width='{w}'/>", "0 0 28 48.5")


def armor_seams():
    lines = ["M0 120L180 92L260 0", "M0 300L140 330L210 400", "M800 110L620 86L560 0", "M800 290L650 320L600 400",
             "M260 0L300 60H500L540 0", "M210 400L250 350H550L600 400", "M180 92L230 200L180 310", "M620 86L570 200L620 320"]
    d = "".join(lines)
    body = (f"<path d='{d}' fill='none' stroke='#000' stroke-opacity='.55' stroke-width='2.4'/>"
            f"<path d='{d}' transform='translate(0 1.4)' fill='none' stroke='#fff' stroke-opacity='.05' stroke-width='1'/>"
            "<g fill='#000' fill-opacity='.45'>" + "".join(f"<circle cx='{x}' cy='{y}' r='2.2'/>" for x, y in ((300, 60), (500, 60), (250, 350), (550, 350), (180, 92), (620, 86))) + "</g>")
    return svg(body, "0 0 800 400", "preserveAspectRatio='xMidYMid slice'")


def emboss_web(dark_op=.45, light_op=.07, light="#ff9aa6"):
    return (f"{web_corner(light, 1.1, light_op, 0, 1.2)} left top/66% auto no-repeat,"
            f"{web_corner('#000', 1.6, dark_op)} left top/66% auto no-repeat")


def knurl(op=.10):
    return f"repeating-conic-gradient(rgba(255,255,255,{op}) 0 3deg,rgba(0,0,0,{op*1.5}) 3deg 6deg)"


KNURL_MASK = "[data-th={t}] .knob i{{-webkit-mask:radial-gradient(circle,transparent 70%,#000 72% 100%);mask:radial-gradient(circle,transparent 70%,#000 72% 100%)}}"
VIGN = "radial-gradient(ellipse at center,transparent 52%,rgba(0,0,0,.6))"

# ------------------------------------------------------------------ TEMALAR (premium)

THEMES = {}

THEMES["tactpad"] = dict(vars={
    "--bg": "radial-gradient(90% 70% at 50% -25%,#161c42 0%,transparent 62%),radial-gradient(55% 60% at 105% 105%,#1b1035 0%,transparent 62%),radial-gradient(50% 50% at -5% 105%,#06222e 0%,transparent 60%),#04050a",
    "--deco1": "radial-gradient(38% 50% at 25% 38%,rgba(70,120,255,.16),transparent 70%),radial-gradient(34% 46% at 76% 60%,rgba(150,90,255,.14),transparent 70%),radial-gradient(30% 40% at 52% 108%,rgba(0,210,255,.10),transparent 70%)",
    "--deco2": grain(.05),
    "--deco3": f"{tactpad_lines()} center/cover no-repeat,{VIGN}",
    "--acc": "#6d8dff", "--acc2": "#a074ff",
    "--disp": "'SF Pro Display',-apple-system,'Segoe UI',sans-serif",
    "--c-bg": "linear-gradient(180deg,rgba(255,255,255,.075),rgba(255,255,255,.012)),rgba(12,14,28,.78)",
    "--c-bd": "rgba(255,255,255,.085)", "--c-fg": "rgba(232,237,255,.92)",
    "--c-sh": "inset 0 1px 0 rgba(255,255,255,.10),inset 0 -1px 0 rgba(0,0,0,.5),0 14px 30px rgba(0,0,0,.55)",
    "--c-on": "linear-gradient(180deg,rgba(120,150,255,.26),rgba(150,110,255,.12)),rgba(16,18,36,.9)", "--c-on-bd": "rgba(160,185,255,.55)", "--glow": "rgba(105,140,255,.42)",
    "--sh-bg": "linear-gradient(180deg,rgba(255,255,255,.09),rgba(255,255,255,.015)),rgba(14,16,32,.82)",
    "--tp-bg": "linear-gradient(135deg,rgba(255,255,255,.07),transparent 38%),linear-gradient(180deg,rgba(18,22,44,.85),rgba(8,10,22,.9))", "--tp-fg": "rgba(220,228,255,.9)",
    "--ring": "radial-gradient(circle,rgba(255,255,255,.012) 56%,rgba(120,150,255,.07) 69%,transparent 70.5%),conic-gradient(from 200deg,rgba(110,170,255,.10),rgba(160,110,255,.02),rgba(110,170,255,.10))", "--ring-bd": "rgba(150,170,255,.14)",
    "--knob": "radial-gradient(circle at 50% 30%,#3a4166 0%,#1e2238 55%,#11131f 100%)", "--knob-on": "radial-gradient(circle at 50% 38%,#3b4796 0%,#1d2150 62%,#10122a 100%)",
    "--knob-deco": knurl(.07), "--knob-bd": "rgba(255,255,255,.12)",
    "--fy": "#74e2cf", "--fbb": "#ff8297", "--fa": "#93b3ff", "--fx": "#e7a7e0",
    "--sym-fx": "drop-shadow(0 0 2px currentColor)",
    "--muted": "rgba(170,180,210,.7)", "--menu-bg": "rgba(8,10,20,.72)",
}, extra=KNURL_MASK.format(t="tactpad") + """
[data-th=tactpad] #deco .d1{animation:tp-aurora 26s ease-in-out infinite alternate}
@keyframes tp-aurora{0%{transform:translate(0,0) scale(1)}50%{transform:translate(3%,-2%) scale(1.08)}100%{transform:translate(-3%,2%) scale(1.04)}}
[data-th=tactpad] .tp-brand{background:linear-gradient(90deg,#9fdcff,#b9a4ff 55%,#f0b6e6);-webkit-background-clip:text;background-clip:text;color:transparent;text-shadow:none}
[data-th=tactpad] .stick.live .ring{box-shadow:0 0 calc(var(--k)*6) rgba(105,140,255,.25),inset 0 0 calc(var(--k)*6) rgba(0,0,0,.5)}
""")

THEMES["spider"] = dict(vars={
    "--bg": "radial-gradient(70% 80% at 15% 10%,rgba(150,15,35,.55),transparent 65%),radial-gradient(70% 80% at 92% 95%,rgba(20,40,110,.55),transparent 65%),linear-gradient(125deg,#2a050c 0%,#1a040a 45%,#080b1d 60%,#05081a 100%)",
    "--deco1": emboss_web(.55, .09) + f",{web_corner('#000', 1.4, .5)} right bottom/58% auto no-repeat",
    "--deco2": f"{hexmicro('#000', .5, 1.4)} 0 0/9px 15.6px",
    "--deco3": f"{grain(.05)},{VIGN}",
    "--acc": "#d42a3c", "--acc2": "#2a4fb8",
    "--disp": "'Avenir Next','SF Pro Display','Segoe UI',sans-serif",
    "--c-bg": f"{hexmicro('#000', .45, 1.3)} 0 0/6px 10.4px,linear-gradient(180deg,rgba(255,255,255,.08),transparent 45%),linear-gradient(180deg,#5a0c18,#33060e)",
    "--c-bd": "rgba(0,0,0,.65)", "--c-fg": "rgba(255,225,228,.92)",
    "--c-sh": "inset 0 1px 0 rgba(255,150,160,.16),inset 0 -2px 4px rgba(0,0,0,.5),0 0 0 1px rgba(255,255,255,.03),0 12px 26px rgba(0,0,0,.6)",
    "--c-on": f"{hexmicro('#000', .4, 1.3)} 0 0/6px 10.4px,linear-gradient(180deg,#8a1626,#561019)", "--c-on-bd": "rgba(255,140,150,.55)", "--glow": "rgba(230,50,70,.45)",
    "--sh-bg": f"{hexmicro('#000', .45, 1.3)} 0 0/6px 10.4px,linear-gradient(180deg,rgba(255,255,255,.08),transparent 50%),linear-gradient(180deg,#14214e,#0a1230)",
    "--tp-bg": f"{web_corner('#000', 1.4, .55)} left top/62% auto no-repeat,{hexmicro('#000', .4, 1.3)} 0 0/6px 10.4px,linear-gradient(180deg,#121d46,#080e28)", "--tp-fg": "rgba(235,240,255,.85)",
    "--dp-bg": f"{hexmicro('#000', .45, 1.3)} 0 0/6px 10.4px,linear-gradient(180deg,#14214e,#0a1230)", "--arrow": "rgba(220,230,255,.7)",
    "--fb-bg": "radial-gradient(120% 80% at 50% 0%,rgba(255,255,255,.95),rgba(255,255,255,0) 55%),radial-gradient(circle at 50% 60%,#e8ecf3 0%,#b9c0ce 70%,#8c94a6 100%)",
    "--ring": f"{web_circle('#7f95d8', .7, .22)} center/100% no-repeat,radial-gradient(circle,#0b1433,#070c22)", "--ring-bd": "rgba(0,0,0,.7)",
    "--knob": f"{web_circle('#000', .9, .55)} center/115% no-repeat,radial-gradient(circle at 50% 35%,#6e1020,#3a0710 75%)",
    "--knob-on": f"{web_circle('#000', .9, .55)} center/115% no-repeat,radial-gradient(circle at 50% 35%,#a01a2e,#5a0c18 75%)",
    "--knob-bd": "rgba(0,0,0,.8)",
    "--fy": "#1b0a12", "--fbb": "#1b0a12", "--fa": "#1b0a12", "--fx": "#1b0a12",
    "--muted": "rgba(240,200,206,.6)", "--menu-bg": "rgba(6,8,22,.75)",
}, extra="""
[data-th=spider] .fb{border:1.5px solid #050507;box-shadow:inset 0 -2px 3px rgba(0,0,0,.25),0 0 0 2px rgba(255,255,255,.05),0 10px 22px rgba(0,0,0,.6)}
[data-th=spider] .fb.on{filter:brightness(.92);box-shadow:0 0 calc(var(--k)*5) rgba(255,255,255,.35)}
[data-th=spider] #deco .d2{-webkit-mask:linear-gradient(125deg,#000 20%,transparent 50%,#000 85%);mask:linear-gradient(125deg,#000 20%,transparent 50%,#000 85%);opacity:.7}
""")

THEMES["iron"] = dict(vars={
    "--bg": "radial-gradient(60% 55% at 50% 45%,rgba(90,20,14,.30),transparent 70%),radial-gradient(40% 40% at 50% 48%,rgba(80,200,230,.06),transparent 70%),linear-gradient(160deg,#141012 0%,#0a090b 55%,#120d09 100%)",
    "--deco1": f"{armor_seams()} center/cover no-repeat",
    "--deco2": f"{iron_hud()} center/cover no-repeat",
    "--deco3": f"{grain(.045)},{VIGN}",
    "--acc": "#c8322a", "--acc2": "#c89a4a",
    "--disp": "'Avenir Next','SF Pro Display','Segoe UI',sans-serif",
    "--c-bg": f"{brushed(.07)},linear-gradient(180deg,#8a1a14 0%,#5a0e0a 46%,#3a0806 52%,#4c0b08 100%)",
    "--c-bd": "rgba(214,170,95,.55)", "--c-fg": "#f6e3c6",
    "--c-sh": "inset 0 1px 0 rgba(255,210,180,.30),inset 0 -2px 6px rgba(0,0,0,.55),0 12px 28px rgba(0,0,0,.65)",
    "--c-on": f"{brushed(.07)},linear-gradient(180deg,#b0241b 0%,#7a120c 50%,#5a0d09 100%)", "--c-on-bd": "rgba(150,235,255,.75)", "--glow": "rgba(120,225,255,.45)",
    "--sh-bg": f"{brushed(.16)},linear-gradient(180deg,#e2bd78 0%,#b08340 46%,#7c5823 54%,#a07438 100%)",
    "--tp-bg": f"{HEX} 0 0/12px 20.8px,linear-gradient(180deg,rgba(14,26,34,.95),rgba(6,10,14,.97))", "--tp-fg": "rgba(150,235,255,.9)",
    "--dp-bg": f"{brushed(.06)},linear-gradient(180deg,#2a2426,#151214)", "--arrow": "rgba(150,235,255,.85)",
    "--fb-bg": f"{brushed(.05)},radial-gradient(circle at 50% 35%,#2a2224,#120e10)",
    "--ring": "radial-gradient(circle,#100c0d 0 70%,transparent 70.5%),repeating-conic-gradient(rgba(150,235,255,.28) 0 1.2deg,transparent 1.2deg 10deg),#0c0a0b", "--ring-bd": "rgba(214,170,95,.45)",
    "--knob": "radial-gradient(circle,#effdff 0 7%,#9af0ff 12%,#2aa3c4 22%,#0c394b 34%,#17191e 48%,#26282e 100%)",
    "--knob-on": "radial-gradient(circle,#fff 0 10%,#c2f8ff 17%,#46c9ec 28%,#0f4a61 42%,#17191e 54%)",
    "--knob-deco": "repeating-conic-gradient(from 8deg,rgba(150,240,255,.55) 0 10deg,transparent 10deg 30deg)",
    "--knob-bd": "rgba(214,170,95,.7)",
    "--fy": "#9af0ff", "--fbb": "#9af0ff", "--fa": "#9af0ff", "--fx": "#9af0ff",
    "--sym-fx": "drop-shadow(0 0 2px rgba(120,230,255,.8))",
    "--muted": "rgba(220,190,135,.75)", "--menu-bg": "rgba(12,8,8,.78)",
}, extra="""
[data-th=iron] .shoulder{color:#2e1806;text-shadow:0 1px 0 rgba(255,235,190,.45)}
[data-th=iron] .shoulder.on{color:#fff;text-shadow:none}
[data-th=iron] .fb{border-color:rgba(214,170,95,.6)}
[data-th=iron] .knob i{-webkit-mask:radial-gradient(circle,transparent 50%,#000 51% 63%,transparent 64%);mask:radial-gradient(circle,transparent 50%,#000 51% 63%,transparent 64%)}
[data-th=iron] .knob{animation:iron-pulse 3.2s ease-in-out infinite}
@keyframes iron-pulse{0%,100%{box-shadow:0 0 calc(var(--k)*2) rgba(130,235,255,.30),0 calc(var(--k)*2) calc(var(--k)*5) rgba(0,0,0,.6)}50%{box-shadow:0 0 calc(var(--k)*5) rgba(130,235,255,.6),0 calc(var(--k)*2) calc(var(--k)*5) rgba(0,0,0,.6)}}
[data-th=iron] #deco .d2{opacity:.38;-webkit-mask:radial-gradient(55% 75% at 50% 50%,#000 30%,transparent 75%);mask:radial-gradient(55% 75% at 50% 50%,#000 30%,transparent 75%)}
[data-th=iron] .tp-brand{letter-spacing:.42em;font-weight:500}
""")

THEMES["hulk"] = dict(vars={
    "--bg": "radial-gradient(70% 55% at 50% 118%,rgba(70,170,45,.22),transparent 65%),radial-gradient(55% 55% at 0% 0%,rgba(70,30,95,.30),transparent 62%),radial-gradient(50% 50% at 100% 0%,rgba(30,60,20,.4),transparent 60%),linear-gradient(180deg,#0a0e0a,#050705)",
    "--deco1": f"{cracks(.6, .16, 3, .7, 8)} center/cover no-repeat",
    "--deco2": f"{gamma_dots(36, .45, 1.6)} center/cover no-repeat",
    "--deco3": f"{grain(.06, False)},{grain(.035)},{VIGN}",
    "--acc": "#5fc93a", "--acc2": "#6b3d94",
    "--disp": "'Avenir Next Condensed','Avenir Next','Segoe UI',sans-serif",
    "--c-bg": f"{grain(.10, False, 1.2, 90)},linear-gradient(180deg,rgba(255,255,255,.05),transparent 45%),linear-gradient(180deg,#263f1b,#132210)",
    "--c-bd": "rgba(150,240,100,.16)", "--c-fg": "rgba(225,245,210,.9)",
    "--c-sh": "inset 0 1px 0 rgba(200,255,160,.10),inset 0 -2px 5px rgba(0,0,0,.5),0 12px 26px rgba(0,0,0,.6)",
    "--c-on": f"{grain(.10, False, 1.2, 90)},linear-gradient(180deg,#3d6e22,#1f3a10)", "--c-on-bd": "rgba(170,255,100,.6)", "--glow": "rgba(130,240,60,.45)",
    "--sh-bg": f"{grain(.10, False, 1.2, 90)},linear-gradient(180deg,rgba(255,255,255,.06),transparent 50%),linear-gradient(180deg,#33194a,#1a0c27)",
    "--tp-bg": f"{cracks(.5, .2, 2, .6, 5)} center/180% no-repeat,linear-gradient(180deg,#1c1028,#0e0816)", "--tp-fg": "rgba(170,255,110,.85)",
    "--dp-bg": f"{grain(.10, False, 1.2, 90)},linear-gradient(180deg,#22371a,#11200d)",
    "--fb-bg": f"{grain(.08, False, 1.2, 90)},radial-gradient(circle at 50% 35%,#21331a,#0d170a)",
    "--ring": f"{cracks(.5, .25, 2, .6, 5)} center/240% no-repeat,radial-gradient(circle,#0e170b,#080d06)", "--ring-bd": "rgba(110,60,150,.45)",
    "--knob": f"{VEINS} center/100% no-repeat,radial-gradient(circle at 50% 35%,#4a7e2c,#1f3d12 72%)",
    "--knob-on": f"{VEINS} center/100% no-repeat,radial-gradient(circle at 50% 35%,#6fb43c,#2e5a17 72%)",
    "--knob-bd": "rgba(110,60,150,.6)",
    "--fy": "#a6f06a", "--fbb": "#f0a458", "--fa": "#78e8c8", "--fx": "#bf98f0",
    "--sym-fx": "drop-shadow(0 0 1.5px currentColor)",
    "--muted": "rgba(160,200,140,.65)", "--menu-bg": "rgba(8,12,6,.78)",
}, extra="""
[data-th=hulk] #deco .d2{animation:hulk-flicker 5s ease-in-out infinite}
@keyframes hulk-flicker{0%,100%{opacity:.5}45%{opacity:.9}60%{opacity:.65}}
[data-th=hulk] .shoulder,[data-th=hulk] .tp-brand{letter-spacing:.2em}
""")

THEMES["thor"] = dict(vars={
    "--bg": "radial-gradient(50% 42% at 70% 12%,rgba(120,150,215,.16),transparent 65%),radial-gradient(45% 40% at 18% 25%,rgba(70,90,140,.14),transparent 62%),linear-gradient(180deg,#0e131e 0%,#080b12 60%,#05060a 100%)",
    "--deco1": "radial-gradient(30% 20% at 22% 16%,rgba(190,205,235,.07),transparent 70%),radial-gradient(34% 18% at 56% 9%,rgba(190,205,235,.06),transparent 70%),radial-gradient(26% 16% at 86% 28%,rgba(190,205,235,.05),transparent 70%)",
    "--deco2": f"{lightning(.5, .55, 1.2, 6)} center/cover no-repeat",
    "--deco3": f"{rune_band('#c9a35a', .22)} center bottom/100% 18px no-repeat,{grain(.045)},{VIGN}",
    "--acc": "#7fa8e8", "--acc2": "#9b1b24",
    "--disp": "'Optima','Avenir Next','Segoe UI',serif",
    "--c-bg": f"{brushed(.09)},linear-gradient(180deg,rgba(255,255,255,.07),transparent 50%),linear-gradient(180deg,#323949,#1a1f2a)",
    "--c-bd": "rgba(200,215,240,.13)", "--c-fg": "rgba(232,238,248,.92)",
    "--c-sh": "inset 0 1px 0 rgba(230,240,255,.16),inset 0 -2px 5px rgba(0,0,0,.5),0 12px 28px rgba(0,0,0,.6)",
    "--c-on": f"{brushed(.09)},linear-gradient(180deg,#465672,#283246)", "--c-on-bd": "rgba(160,205,255,.65)", "--glow": "rgba(130,185,255,.5)",
    "--sh-bg": f"{grain(.07, False, 1.1, 90)},radial-gradient(120% 90% at 50% 0%,#7e1820,#3e080e)",
    "--tp-bg": f"{rune_band('#c9a35a', .42)} center/86% 34% no-repeat,linear-gradient(180deg,#1b2131,#0e121c)", "--tp-fg": "rgba(225,205,160,.9)",
    "--dp-bg": f"{brushed(.09)},linear-gradient(180deg,#323949,#1a1f2a)", "--arrow": "rgba(200,215,240,.7)",
    "--fb-bg": f"{brushed(.06)},radial-gradient(circle at 50% 35%,#2a3142,#12161f)",
    "--ring": f"{rune_ring('#c9a35a', .55)} center/100% no-repeat,radial-gradient(circle,#0c1019,#141a26)", "--ring-bd": "rgba(201,163,90,.3)",
    "--knob": "radial-gradient(circle at 42% 30%,#f2f4f8 0%,#b3bbc8 38%,#6a7383 75%,#444b58 100%)",
    "--knob-on": "radial-gradient(circle at 42% 30%,#ffffff 0%,#cfe2ff 38%,#7b95c4 75%,#4b5a78 100%)",
    "--knob-deco": "repeating-conic-gradient(rgba(30,40,60,.22) 0 2deg,transparent 2deg 22.5deg)",
    "--knob-bd": "rgba(201,163,90,.55)",
    "--fy": "#dcc07a", "--fbb": "#d9645c", "--fa": "#a3c6f5", "--fx": "#cfd5e2",
    "--muted": "rgba(170,185,210,.65)", "--menu-bg": "rgba(6,8,14,.76)",
}, extra="""
[data-th=thor] .shoulder{color:rgba(255,235,230,.92)}
[data-th=thor] #deco .d1{animation:thor-clouds 50s ease-in-out infinite alternate}
@keyframes thor-clouds{from{transform:translateX(-3%)}to{transform:translateX(3%)}}
[data-th=thor] #deco .d2{opacity:0;animation:thor-flash 9s linear infinite}
@keyframes thor-flash{0%,88%,100%{opacity:0}89%{opacity:.8}90%{opacity:.15}91.2%{opacity:.6}93.5%{opacity:0}}
[data-th=thor] #pad::after{content:"";position:absolute;inset:0;pointer-events:none;animation:thor-sky 9s linear infinite}
@keyframes thor-sky{0%,88%,100%{background:rgba(170,200,255,0)}89%{background:rgba(170,200,255,.06)}91.2%{background:rgba(170,200,255,.04)}93.5%{background:rgba(170,200,255,0)}}
[data-th=thor] .tp-brand{letter-spacing:.38em;font-weight:500}
""")

THEMES["batman"] = dict(vars={
    "--bg": "radial-gradient(60% 75% at 50% 125%,rgba(90,100,130,.16),transparent 65%),radial-gradient(35% 40% at 24% 22%,rgba(200,205,220,.05),transparent 70%),linear-gradient(180deg,#09090d,#040406)",
    "--deco1": f"linear-gradient(180deg,transparent 55%,rgba(30,34,48,.35) 78%,transparent 100%),{skyline('#0e1016', '#08090c', .35)} center bottom/100% 55% no-repeat",
    "--deco2": f"{bats()} center/cover no-repeat,radial-gradient(circle at 25% 30%,rgba(250,248,240,.92) 0 1.25%,rgba(230,228,220,.35) 1.45%,rgba(220,220,210,.07) 2.4%,transparent 11%)",
    "--deco3": f"repeating-linear-gradient(100deg,transparent 0 9px,rgba(170,185,220,.022) 9px 10px) 0 0/200% 200%,{grain(.05)},{VIGN}",
    "--acc": "#c9a24c", "--acc2": "#5a4a26",
    "--disp": "'Avenir Next Condensed','Avenir Next','Segoe UI',sans-serif",
    "--c-bg": f"linear-gradient(180deg,rgba(255,255,255,.06),rgba(0,0,0,.25)),{carbon(.42)}",
    "--c-bd": "rgba(201,162,76,.26)", "--c-fg": "rgba(222,196,130,.92)",
    "--c-sh": "inset 0 1px 0 rgba(255,255,255,.06),inset 0 -2px 4px rgba(0,0,0,.6),0 14px 30px rgba(0,0,0,.75)",
    "--c-on": f"linear-gradient(180deg,rgba(201,162,76,.22),rgba(0,0,0,.2)),{carbon(.42)}", "--c-on-bd": "rgba(230,195,110,.75)", "--glow": "rgba(220,180,90,.35)",
    "--sh-bg": f"linear-gradient(180deg,rgba(255,255,255,.07),rgba(0,0,0,.3)),{carbon(.42)}",
    "--tp-bg": f"linear-gradient(180deg,rgba(255,255,255,.05),rgba(0,0,0,.35)),{carbon(.42)}", "--tp-fg": "rgba(222,196,130,.85)",
    "--dp-bg": f"linear-gradient(180deg,rgba(255,255,255,.06),rgba(0,0,0,.25)),{carbon(.42)}", "--arrow": "rgba(222,196,130,.8)",
    "--fb-bg": "radial-gradient(circle at 50% 30%,#1d1e23,#0b0b0e)",
    "--ring": "radial-gradient(circle,#09090c 0 66%,rgba(201,162,76,.22) 67%,#09090c 68.5%)", "--ring-bd": "rgba(201,162,76,.22)",
    "--knob": f"radial-gradient(circle at 45% 25%,rgba(255,255,255,.10),transparent 55%),{carbon(.3)}",
    "--knob-on": f"radial-gradient(circle at 45% 25%,rgba(230,195,110,.25),transparent 60%),{carbon(.3)}",
    "--knob-deco": "radial-gradient(circle,transparent 64%,rgba(201,162,76,.5) 66%,transparent 68%)",
    "--knob-bd": "rgba(201,162,76,.45)",
    "--fy": "#c9a24c", "--fbb": "#c9a24c", "--fa": "#c9a24c", "--fx": "#c9a24c",
    "--muted": "rgba(160,150,125,.7)", "--menu-bg": "rgba(4,4,6,.82)",
}, extra="""
[data-th=batman] .fb{border-color:rgba(201,162,76,.38)}
[data-th=batman] .fb.on{box-shadow:0 0 calc(var(--k)*5) rgba(220,180,90,.4),inset 0 0 0 1px rgba(230,195,110,.7);filter:none}
[data-th=batman] #deco .d3{animation:bat-rain .7s linear infinite}
@keyframes bat-rain{from{background-position:0 0,0 0,0 0}to{background-position:-30px 120px,0 0,0 0}}
[data-th=batman] .tp-brand{letter-spacing:.5em;font-weight:500}
[data-th=batman] .shoulder{letter-spacing:.2em}
""")

THEMES["barbie"] = dict(vars={
    "--bg": "radial-gradient(70% 60% at 18% -5%,rgba(255,200,222,.32),transparent 60%),radial-gradient(60% 65% at 100% 105%,rgba(90,10,50,.65),transparent 65%),linear-gradient(160deg,#b8336d 0%,#86194f 50%,#4e0b2e 100%)",
    "--deco1": f"{glitter(.75)},{sparkles(18, .45, .6)} center/cover no-repeat",
    "--deco2": "linear-gradient(115deg,transparent 30%,rgba(255,255,255,.07) 44%,rgba(255,255,255,.12) 48%,rgba(255,255,255,.07) 52%,transparent 66%) 0 0/250% 100% no-repeat",
    "--deco3": f"{grain(.04)},radial-gradient(ellipse at center,transparent 55%,rgba(50,0,25,.55))",
    "--acc": "#e05a93", "--acc2": "#c9927a",
    "--disp": "'Didot','Bodoni 72','Avenir Next',serif",
    "--c-bg": "linear-gradient(180deg,rgba(255,255,255,.55),rgba(255,255,255,0) 48%),linear-gradient(180deg,#f3cfc4 0%,#dea596 50%,#c58372 56%,#dca293 100%)",
    "--c-bd": "rgba(255,240,236,.65)", "--c-fg": "#6e1b3d",
    "--c-sh": "inset 0 1px 0 rgba(255,255,255,.75),inset 0 -2px 4px rgba(120,40,50,.3),0 12px 24px rgba(60,0,25,.45)",
    "--c-on": "linear-gradient(180deg,rgba(255,255,255,.65),rgba(255,255,255,0) 50%),linear-gradient(180deg,#fbe3ea,#efbccb)", "--c-on-bd": "#fff", "--glow": "rgba(255,225,238,.6)",
    "--sh-bg": "radial-gradient(130% 80% at 50% 0%,#fffafc 0%,#f4d6e0 55%,#e3b2c4 100%)",
    "--tp-bg": f"{glitter(.6, 120, '#fff')},linear-gradient(180deg,rgba(255,255,255,.45),rgba(255,255,255,0) 50%),linear-gradient(180deg,#e9b6a8,#c98676)", "--tp-fg": "#6e1b3d",
    "--dp-bg": "radial-gradient(130% 80% at 50% 0%,#fffafc 0%,#f4d6e0 55%,#e3b2c4 100%)", "--arrow": "#9c3a62",
    "--fb-bg": "radial-gradient(circle at 40% 28%,#ffffff 0%,#fdf2f6 30%,#efd3de 70%,#dcaabd 100%)",
    "--ring": "radial-gradient(circle,rgba(255,255,255,.06) 0 62%,rgba(240,195,180,.55) 66%,rgba(255,255,255,.08) 70%)", "--ring-bd": "rgba(240,200,185,.55)",
    "--knob": "radial-gradient(circle at 38% 28%,#ffffff 0 12%,#fbeef3 34%,#eccbd7 68%,#d6a0b5 100%)",
    "--knob-on": "radial-gradient(circle at 38% 28%,#ffffff 0 12%,#ffd6e5 40%,#e98fb3 100%)",
    "--knob-bd": "rgba(225,175,160,.9)",
    "--fy": "#b0245f", "--fbb": "#7a3b8f", "--fa": "#2a8c95", "--fx": "#d8507f",
    "--muted": "rgba(255,225,236,.78)", "--menu-bg": "rgba(70,5,35,.55)",
}, extra="""
[data-th=barbie] .shoulder{color:#7a2347;letter-spacing:.16em}
[data-th=barbie] .thumb,[data-th=barbie] .home{color:#9c3a62}
[data-th=barbie] .small svg{color:#6e1b3d}
[data-th=barbie] .fb{border-color:rgba(214,160,140,.85)}
[data-th=barbie] #deco .d2{animation:bb-sheen 9s ease-in-out infinite}
@keyframes bb-sheen{0%{background-position:120% 0}100%{background-position:-120% 0}}
[data-th=barbie] #deco .d1{animation:bb-twinkle 3.5s ease-in-out infinite alternate}
@keyframes bb-twinkle{from{opacity:.55}to{opacity:1}}
[data-th=barbie] .tp-brand{font-style:italic;letter-spacing:.3em;font-weight:500;text-shadow:0 1px 0 rgba(255,255,255,.4)}
[data-th=barbie] .knob{box-shadow:0 calc(var(--k)*2) calc(var(--k)*5) rgba(60,0,25,.5),inset 0 1px 0 #fff}
""")


def main() -> None:
    out = ["/* Otomatik üretildi: tools/build_themes.py — elle düzenlemeyin */"]
    for name, t in THEMES.items():
        decl = ";".join(f"{k}:{v}" for k, v in t["vars"].items())
        out.append(f"[data-th={name}]{{{decl}}}")
        out.append(t["extra"].strip())
    OUT.write_text("\n".join(out) + "\n", "utf-8")
    print(f"{OUT} yazıldı ({OUT.stat().st_size/1024:.0f} KB)")


if __name__ == "__main__":
    main()
