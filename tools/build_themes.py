#!/usr/bin/env python3
"""TactPad tema oluşturucu: web/themes.css dosyasını üretir.

Tüm desenler (ağ, HUD, çatlak, şimşek, rün, şehir silüeti, ışıltı...) burada SVG olarak
çizilir ve CSS'e gömülür. Resmi logo / telifli görsel kullanılmaz; her tema karakterin renk
ve motif dünyasından özgün olarak tasarlanmıştır.

Çalıştırma:  python3 tools/build_themes.py
"""
import hashlib
import json
import math
import random
import re
import shutil
from pathlib import Path
from urllib.parse import quote, unquote

OUT = Path(__file__).resolve().parent.parent / "web" / "themes.css"

from art63 import (stars, aurora_curtain, mountains_snow, light_rays, caustics, bubbles, seabed, fish_school, lava_cracks, basalt,  # noqa: E402
                   lava_river, embers, volcano, sakura_branch, petals_fall, fuji_moon, neon_city, neon_grid, glitch_bars, snow, string_lights,
                   winter_ground, ornament, snowflake, vice_sunset, palms, birds, flapping_bats, spider_emblem, neon_emblem, sakura_flower_svg, vi_mark)
from art62 import f30_grille, mjolnir, spider_chest, spider_mask, spider_city, spider_swing, gs_flare, gs_glow_core  # noqa: E402


def U(s: str) -> str:
    """Hazır bir <svg> belgesini CSS url()'sine çevirir."""
    return 'url("data:image/svg+xml,' + quote(s, safe=" =:/'(),.-") + '")'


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


def nano_plates():
    """Nano-teknoloji zırh plakaları: altın çizgili altıgen plakalar."""
    b = []
    r = 26
    w = r * math.sqrt(3)
    for row in range(-1, 12):
        for col in range(-1, 20):
            cx = col * w + (w / 2 if row % 2 else 0); cy = row * r * 1.5
            pts = " ".join(f"{cx + r * .94 * math.cos(math.radians(60 * k - 30)):.1f},{cy + r * .94 * math.sin(math.radians(60 * k - 30)):.1f}" for k in range(6))
            shade = .05 + .05 * ((row * 7 + col * 3) % 4) / 3
            b.append(f"<polygon points='{pts}' fill='#ff3b2a' fill-opacity='{shade:.3f}' stroke='#e9b45a' stroke-opacity='.22' stroke-width='1.2'/>")
    return svg("".join(b), "0 0 800 400", "preserveAspectRatio='xMidYMid slice'")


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

# ------------------------------------------------------------------ AMBLEMLER (özgün, geometrik / low-poly)
# Resmi logo değildir; her biri konuyu çağrıştıran özgün çizimdir.

def poly(pts, fill, op=1):
    return f"<path d='M{'L'.join(f'{x} {y}' for x, y in pts)}Z' fill='{fill}' fill-opacity='{op}'/>"


def em_eagle(c="#fff", eye="#000"):
    f = [((20, 95), (18, 55), (40, 60), .62), ((18, 55), (35, 28), (40, 60), .9), ((35, 28), (58, 26), (40, 60), 1),
         ((58, 26), (70, 32), (55, 50), (40, 60), .82), ((40, 60), (55, 50), (62, 70), .7), ((20, 95), (40, 60), (62, 70), (52, 95), .55),
         ((70, 32), (78, 38), (96, 52), (74, 50), 1), ((74, 50), (96, 52), (86, 58), (74, 56), .72), ((55, 50), (70, 32), (74, 50), (74, 56), .86),
         ((18, 55), (6, 62), (20, 66), .7), ((20, 68), (8, 78), (22, 80), .6), ((22, 82), (12, 92), (26, 92), .5)]
    body = "".join(poly(p[:-1], c, p[-1]) for p in f)
    body += f"<path d='M62 35L71 37L65 41Z' fill='{eye}'/><path d='M57 31L73 33' stroke='{eye}' stroke-width='2' stroke-linecap='round' stroke-opacity='.8'/>"
    return body


def em_canary(c="#ffd21f", dark="#0b1f4b", beak="#f29b00"):
    f = [((22, 34), (30, 22), (44, 24), (48, 36), 1), ((22, 34), (48, 36), (40, 46), (26, 44), .86), ((26, 44), (40, 46), (48, 36), (50, 62), (36, 62), .8),
         ((48, 36), (70, 44), (78, 62), (50, 62), .95), ((50, 46), (76, 52), (84, 70), (56, 64), .68), ((36, 62), (50, 62), (66, 72), (46, 76), .75),
         ((76, 62), (96, 82), (88, 86), (70, 70), .62)]
    body = "".join(poly(p[:-1], c, p[-1]) for p in f)
    body += poly(((10, 36), (22, 30), (23, 41)), beak) + f"<circle cx='32' cy='32' r='2.6' fill='{dark}'/>"
    body += f"<path d='M47 76L45 88M56 76L56 88M28 90H82' stroke='{dark}' stroke-width='2.4' stroke-linecap='round'/>"
    return body


def em_lion(face="#fdb912", mane="#c8102e", dark="#3b0a10"):
    b = ""
    for i in range(14):
        a0, a1 = (i / 14) * 2 * math.pi, ((i + 1) / 14) * 2 * math.pi
        am = (a0 + a1) / 2
        p = ((50 + 27 * math.cos(a0), 52 + 27 * math.sin(a0)), (50 + 47 * math.cos(am), 52 + 47 * math.sin(am)), (50 + 27 * math.cos(a1), 52 + 27 * math.sin(a1)))
        b += poly([(round(x, 1), round(y, 1)) for x, y in p], mane if i % 2 else face, .92 if i % 2 else .75)
    f = [((38, 30), (62, 30), (50, 42), 1), ((38, 30), (50, 42), (32, 48), .85), ((62, 30), (68, 48), (50, 42), .85),
         ((32, 48), (50, 42), (44, 60), (36, 66), .75), ((68, 48), (64, 66), (56, 60), (50, 42), .75), ((44, 60), (56, 60), (64, 66), (50, 78), (36, 66), .9)]
    b += "".join(poly(p[:-1], face, p[-1]) for p in f)
    b += poly(((34, 28), (38, 18), (44, 30)), face, .8) + poly(((66, 28), (62, 18), (56, 30)), face, .8)
    b += poly(((46, 56), (54, 56), (50, 62)), dark) + poly(((39, 45), (46, 43), (45, 47)), dark) + poly(((61, 45), (54, 43), (55, 47)), dark)
    b += f"<path d='M50 62V67M50 67L45 70M50 67L55 70' stroke='{dark}' stroke-width='1.6' stroke-linecap='round'/>"
    return b


def em_spider(c="#000"):
    legs = ""
    for s in (-1, 1):
        for (a, b2, c2) in (((6, 32), (22, 20), (30, 4)), ((7, 36), (26, 30), (40, 18)), ((7, 42), (26, 50), (40, 64)), ((6, 46), (22, 62), (28, 84))):
            pts = [(50 + s * a[0], a[1]), (50 + s * b2[0], b2[1]), (50 + s * c2[0], c2[1])]
            legs += f"<path d='M{pts[0][0]} {pts[0][1]}L{pts[1][0]} {pts[1][1]}L{pts[2][0]} {pts[2][1]}' fill='none' stroke='{c}' stroke-width='3.2' stroke-linejoin='round' stroke-linecap='round'/>"
    return legs + f"<ellipse cx='50' cy='38' rx='7.5' ry='9' fill='{c}'/><circle cx='50' cy='26' r='4.6' fill='{c}'/><ellipse cx='50' cy='60' rx='9.5' ry='15' fill='{c}'/>"


def em_reactor(c="#8ff0ff"):
    b = f"<circle cx='50' cy='50' r='44' fill='none' stroke='{c}' stroke-width='3' stroke-opacity='.55'/>"
    b += f"<circle cx='50' cy='50' r='36' fill='none' stroke='{c}' stroke-width='7' stroke-dasharray='15.6 3' stroke-opacity='.8'/>"
    b += f"<circle cx='50' cy='50' r='24' fill='none' stroke='{c}' stroke-width='2' stroke-opacity='.7'/>"
    b += f"<circle cx='50' cy='50' r='14' fill='{c}' fill-opacity='.95'/><circle cx='50' cy='50' r='7' fill='#fff'/>"
    return b


def em_gamma(c="#9dff4a"):
    hexp = " ".join(f"{50 + 44 * math.cos(math.radians(60 * i - 90)):.1f},{50 + 44 * math.sin(math.radians(60 * i - 90)):.1f}" for i in range(6))
    hexi = " ".join(f"{50 + 36 * math.cos(math.radians(60 * i - 90)):.1f},{50 + 36 * math.sin(math.radians(60 * i - 90)):.1f}" for i in range(6))
    return (f"<polygon points='{hexp}' fill='none' stroke='{c}' stroke-width='4' stroke-linejoin='round'/>"
            f"<polygon points='{hexi}' fill='{c}' fill-opacity='.12' stroke='{c}' stroke-opacity='.45' stroke-width='1.5'/>"
            f"<path d='M30 34Q40 30 47 44L54 64Q57 74 52 80Q46 82 47 72L55 48Q62 32 72 34' fill='none' stroke='{c}' stroke-width='6' stroke-linecap='round' stroke-linejoin='round'/>")


def em_hammer(c="#d8e2f0", wrap="#7a4a2a", glow="#8fd0ff"):
    return (f"<path d='M24 18H76L80 24V42L76 48H24L20 42V24Z' fill='{c}'/>"
            f"<path d='M24 18H76L72 25H28Z' fill='#fff' fill-opacity='.55'/><path d='M28 41H72L76 48H24Z' fill='#000' fill-opacity='.25'/>"
            f"<path d='M36 25V41M64 25V41' stroke='#000' stroke-opacity='.18' stroke-width='2'/>"
            f"<rect x='45' y='48' width='10' height='38' rx='2' fill='{wrap}'/>"
            + "".join(f"<path d='M45 {52 + k * 6}L55 {55 + k * 6}' stroke='#000' stroke-opacity='.35' stroke-width='1.6'/>" for k in range(5))
            + f"<circle cx='50' cy='91' r='4.5' fill='none' stroke='{c}' stroke-width='2.4'/>"
            f"<path d='M50 18L46 8M50 18L56 6' stroke='{glow}' stroke-width='1.6' stroke-linecap='round' stroke-opacity='.8'/>")


def em_bat(c="#000"):
    return (f"<path d='M50 36L46 27L44 37C35 35 24 31 6 33C15 39 17 47 15 54C21 49 28 51 32 57C34 51 40 51 44 55C46 59 48 63 50 68C52 63 54 59 56 55C60 51 66 51 68 57C72 51 79 49 85 54C83 47 85 39 94 33C76 31 65 35 56 37L54 27Z' fill='{c}'/>")


def em_diamond(c="#fff", tint="#ffd1ec"):
    return (poly(((24, 36), (38, 22), (62, 22), (76, 36)), c, .95) + poly(((24, 36), (76, 36), (50, 84)), tint, .9)
            + poly(((38, 22), (44, 36), (50, 22)), "#fff", .8) + poly(((62, 22), (56, 36), (50, 22)), "#fff", .65)
            + poly(((24, 36), (44, 36), (50, 84)), "#fff", .35) + poly(((76, 36), (56, 36), (50, 84)), "#000", .08)
            + f"<path d='M84 14L86 20L92 22L86 24L84 30L82 24L76 22L82 20Z' fill='#fff'/><path d='M14 62L15.5 66L19.5 67.5L15.5 69L14 73L12.5 69L8.5 67.5L12.5 66Z' fill='#fff' fill-opacity='.85'/>")


def em_tactpad(a="#7fd8ff", b="#a98bff", c="#ff8bd8"):
    return (f"<defs><linearGradient id='t' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='{a}'/><stop offset='.55' stop-color='{b}'/><stop offset='1' stop-color='{c}'/></linearGradient></defs>"
            "<path fill='url(#t)' fill-rule='evenodd' transform='translate(0 -5)' d='M50 30C42 28 30 26 22 29C15 32 12 38 11 46C9 58 8 70 12 77C15 82 22 84 27 79C30 75 32 68 35 64C40 61 46 61 50 61C54 61 60 61 65 64C68 68 70 75 73 79C78 84 85 82 88 77C92 70 91 58 89 46C88 38 85 32 78 29C70 26 58 28 50 30ZM37 31.5H63C65 31.5 66 33 65.6 35L63.8 45.5C63.5 47 62.4 48 61 48H39C37.6 48 36.5 47 36.2 45.5L34.4 35C34 33 35 31.5 37 31.5ZM33.1 55a5.4 5.4 0 1 0 10.8 0a5.4 5.4 0 1 0 -10.8 0zM56.1 55a5.4 5.4 0 1 0 10.8 0a5.4 5.4 0 1 0 -10.8 0zM22.6 37.6h2.8v3.4h3.4v2.8h-3.4v3.4h-2.8v-3.4h-3.4v-2.8h3.4zM74.1 38.2a1.9 1.9 0 1 0 3.8 0a1.9 1.9 0 1 0 -3.8 0zM74.1 46.6a1.9 1.9 0 1 0 3.8 0a1.9 1.9 0 1 0 -3.8 0zM69.89999999999999 42.4a1.9 1.9 0 1 0 3.8 0a1.9 1.9 0 1 0 -3.8 0zM78.3 42.4a1.9 1.9 0 1 0 3.8 0a1.9 1.9 0 1 0 -3.8 0zM48.4 52.5a1.6 1.6 0 1 0 3.2 0a1.6 1.6 0 1 0 -3.2 0z'/>")


def E(body, glow=None, op=1.0):
    g = (f"<filter id='f' x='-30%' y='-30%' width='160%' height='160%'><feGaussianBlur stdDeviation='3' result='b'/>"
         f"<feMerge><feMergeNode in='b'/><feMergeNode in='SourceGraphic'/></feMerge></filter><g filter='url(#f)' opacity='{op}'>{body}</g>") if glow else f"<g opacity='{op}'>{body}</g>"
    return svg(g, "0 0 100 100")


def dots(col, n=40, rmin=.8, rmax=2.4, seed=1, tile=420, opmax=.9):
    random.seed(seed)
    b = "".join(f"<circle cx='{random.uniform(0, tile):.0f}' cy='{random.uniform(0, tile):.0f}' r='{random.uniform(rmin, rmax):.1f}' fill='{col}' fill-opacity='{random.uniform(.25, opmax):.2f}'/>" for _ in range(n))
    return svg(b, f"0 0 {tile} {tile}")


def hearts(n=14, seed=2, tile=420):
    random.seed(seed)
    h = "M0 6C0 0 8-2 10 4 12-2 20 0 20 6 20 13 10 19 10 19S0 13 0 6Z"
    b = "".join(f"<path transform='translate({random.uniform(0, tile):.0f} {random.uniform(0, tile):.0f}) scale({random.uniform(.4, 1):.2f})' d='{h}' fill='#fff' fill-opacity='{random.uniform(.12, .4):.2f}'/>" for _ in range(n))
    b += "".join(f"<circle cx='{random.uniform(0, tile):.0f}' cy='{random.uniform(0, tile):.0f}' r='{random.uniform(3, 9):.0f}' fill='none' stroke='#fff' stroke-opacity='{random.uniform(.15, .4):.2f}' stroke-width='1.2'/>" for _ in range(10))
    return svg(b, f"0 0 {tile} {tile}")


def stripes(c1, c2, w=26, ang=0, op=1):
    return f"repeating-linear-gradient({90 + ang}deg,{c1} 0 {w}px,{c2} {w}px {w * 2}px)"


def beam(col):
    return f"conic-gradient(from 168deg at 50% 100%,transparent 0deg,{col} 10deg,{col} 14deg,transparent 24deg)"


SWEEP = "linear-gradient(105deg,transparent 0 40%,rgba(255,255,255,.10) 47%,rgba(255,255,255,.22) 50%,rgba(255,255,255,.10) 53%,transparent 60% 100%)"

# Ortak animasyonlar (yalnızca transform/opacity: iPhone'da akıcı)
COMMON = """
@keyframes tp-rise{from{transform:translate3d(0,0,0)}to{transform:translate3d(0,-420px,0)}}
@keyframes tp-fall{from{transform:translate3d(0,-420px,0)}to{transform:translate3d(0,0,0)}}
@keyframes tp-sweep{0%,55%{transform:translate3d(-120%,0,0)}85%,100%{transform:translate3d(120%,0,0)}}
@keyframes tp-breathe{0%,100%{transform:scale(1);opacity:var(--em-op)}50%{transform:scale(1.06);opacity:calc(var(--em-op)*1.6)}}
@keyframes tp-ripple{0%{transform:scale(.25);opacity:.7}80%,100%{transform:scale(1.5);opacity:0}}
@keyframes tp-spin{to{transform:rotate(360deg)}}
@keyframes tp-spinr{to{transform:rotate(-360deg)}}
@keyframes tp-pulse{0%,100%{opacity:.45}50%{opacity:1}}
@keyframes tp-drift{from{transform:translate3d(-4%,0,0)}to{transform:translate3d(4%,0,0)}}
@keyframes tp-fly{from{transform:translate3d(-60%,0,0)}to{transform:translate3d(160%,-12%,0)}}
@keyframes tp-beamL{0%,100%{transform:rotate(-28deg)}50%{transform:rotate(6deg)}}
@keyframes tp-beamR{0%,100%{transform:rotate(26deg)}50%{transform:rotate(-8deg)}}
@keyframes tp-flash{0%,100%{opacity:0}2%{opacity:1}4%{opacity:.15}6.5%{opacity:.9}10%{opacity:0}}
@keyframes tp-rain{from{transform:translate3d(0,0,0)}to{transform:translate3d(-60px,240px,0)}}
@keyframes tp-flicker{0%,100%{opacity:.55}20%{opacity:.85}35%{opacity:.6}55%{opacity:1}75%{opacity:.7}}
#deco .a{display:none;position:absolute;pointer-events:none;will-change:transform,opacity}
#deco .em{position:absolute;left:50%;top:52%;width:min(46vh,46vw);height:min(46vh,46vw);margin:calc(min(46vh,46vw)/-2) 0 0 calc(min(46vh,46vw)/-2);background:var(--emblem) center/contain no-repeat;opacity:var(--em-op,.1);animation:tp-breathe 6s ease-in-out infinite;will-change:transform,opacity}
body.has-logo #deco .em{background-image:var(--custom-logo)}
"""

THEMES = {}


def T(name, vars, extra):
    THEMES[name] = dict(vars=vars, extra=extra)


# ---------------- TactPad Original: neon obsidyen, canlı aurora
T("tactpad", {
    "--bg": "radial-gradient(90% 70% at 50% -25%,#1d2660 0%,transparent 62%),radial-gradient(55% 60% at 105% 105%,#2a1350 0%,transparent 62%),radial-gradient(50% 50% at -5% 105%,#07324a 0%,transparent 60%),#05060e",
    "--deco1": "radial-gradient(38% 50% at 25% 38%,rgba(60,130,255,.34),transparent 70%),radial-gradient(34% 46% at 76% 60%,rgba(170,90,255,.30),transparent 70%),radial-gradient(30% 40% at 52% 108%,rgba(0,220,255,.22),transparent 70%),radial-gradient(22% 30% at 90% 8%,rgba(255,90,200,.18),transparent 70%)",
    "--deco2": grain(.045), "--deco3": f"{tactpad_lines()} center/cover no-repeat",
    "--emblem": E(em_tactpad(), True), "--em-op": ".06",
    "--acc": "#6d8dff", "--acc2": "#b074ff",
    "--disp": "'SF Pro Display',-apple-system,'Segoe UI',sans-serif",
    "--c-bg": "linear-gradient(180deg,rgba(255,255,255,.09),rgba(255,255,255,.015)),rgba(14,16,34,.72)",
    "--c-bd": "rgba(150,175,255,.16)", "--c-fg": "rgba(236,240,255,.95)",
    "--c-sh": "inset 0 1px 0 rgba(255,255,255,.12),inset 0 -1px 0 rgba(0,0,0,.5),0 14px 30px rgba(0,0,0,.5)",
    "--c-on": "linear-gradient(180deg,rgba(110,150,255,.45),rgba(170,110,255,.25)),rgba(16,18,40,.9)", "--c-on-bd": "rgba(170,195,255,.8)", "--glow": "rgba(110,150,255,.6)",
    "--sh-bg": "linear-gradient(180deg,rgba(130,160,255,.22),rgba(255,255,255,.02)),rgba(14,16,34,.8)",
    "--tp-bg": "linear-gradient(135deg,rgba(255,255,255,.08),transparent 38%),linear-gradient(180deg,rgba(22,26,56,.85),rgba(10,12,28,.9))", "--tp-fg": "#e6ebff",
    "--ring": "radial-gradient(circle,rgba(255,255,255,.012) 56%,rgba(120,150,255,.09) 69%,transparent 70.5%),conic-gradient(from 200deg,rgba(110,170,255,.16),rgba(170,110,255,.04),rgba(110,170,255,.16))", "--ring-bd": "rgba(150,170,255,.2)",
    "--knob": "radial-gradient(circle at 50% 30%,#46508a 0%,#232850 55%,#13152b 100%)", "--knob-on": "radial-gradient(circle at 50% 30%,#7f95ff 0%,#3b3fa0 60%,#1b1d48 100%)",
    "--knob-deco": knurl(.08), "--knob-bd": "rgba(170,190,255,.25)",
    "--fy": "#5ff0d6", "--fbb": "#ff7a94", "--fa": "#8fb0ff", "--fx": "#f09ae6",
    "--sym-fx": "drop-shadow(0 0 3px currentColor)",
    "--muted": "rgba(180,190,225,.75)", "--menu-bg": "rgba(8,10,24,.72)",
}, KNURL_MASK.format(t="tactpad") + f"""
[data-th=tactpad] #deco .d1{{animation:tp-aurora 16s ease-in-out infinite alternate}}
@keyframes tp-aurora{{0%{{transform:translate(0,0) scale(1) rotate(0)}}50%{{transform:translate(4%,-3%) scale(1.12) rotate(4deg)}}100%{{transform:translate(-4%,3%) scale(1.06) rotate(-3deg)}}}}
[data-th=tactpad] #deco .a1{{display:block;background:{dots('#9fd4ff', 34, .7, 1.8, 3)} 0 0/420px 420px}}
[data-th=tactpad] #deco .a1{{animation-duration:22s}}
[data-th=tactpad] #deco .a2{{display:block}}
[data-th=tactpad] .tp-brand{{background:linear-gradient(90deg,#9fdcff,#c3a8ff 50%,#ffb6e6,#9fdcff);background-size:200% 100%;-webkit-background-clip:text;background-clip:text;color:transparent;animation:tp-shine 6s linear infinite}}
@keyframes tp-shine{{to{{background-position:200% 0}}}}
[data-th=tactpad] .stick.live .ring{{box-shadow:0 0 calc(var(--k)*7) rgba(110,150,255,.45),inset 0 0 calc(var(--k)*6) rgba(0,0,0,.5)}}
""")

# ---------------- Spider-Man (v6.3, premium): mat siyah, ince kabartma ağ, kırmızı vurgu, örümcek hissi
SP_FINE = web_circle('#ffffff', .5, .045)
T("spider", {
    "--bg": "radial-gradient(60% 80% at 0% 100%,rgba(200,16,46,.30),transparent 62%),radial-gradient(55% 70% at 100% 0%,rgba(40,70,200,.18),transparent 62%),radial-gradient(70% 70% at 50% 50%,#141118,#08070b 75%)",
    "--deco1": f"{SP_FINE} 50% 50%/150vh 150vh no-repeat,{web_corner('#ffffff', .7, .10)} right top/44% auto no-repeat,{web_corner('#ffffff', .6, .07)} left bottom/34% auto no-repeat",
    "--deco2": f"{hexmicro('#000', .35, 1.1)} 0 0/7px 12.1px",
    "--deco3": f"{grain(.035)},radial-gradient(ellipse at center,transparent 52%,rgba(0,0,0,.7))",
    "--emblem": U(spider_emblem()), "--em-op": ".5",
    "--acc": "#e8283f", "--acc2": "#3a5cd8",
    "--disp": "'Avenir Next','SF Pro Display','Segoe UI',sans-serif",
    "--c-bg": "linear-gradient(180deg,rgba(255,255,255,.10),rgba(255,255,255,0) 48%),linear-gradient(180deg,#1a171d,#0b0a0d)",
    "--c-bd": "rgba(232,40,63,.38)", "--c-fg": "#f4f4f6",
    "--c-sh": "inset 0 1px 0 rgba(255,255,255,.14),inset 0 -2px 5px rgba(0,0,0,.6),0 12px 26px rgba(0,0,0,.6)",
    "--c-on": "radial-gradient(120% 100% at 50% 0%,#ff4a60,#c0112c 60%,#5a0714)", "--c-on-bd": "#ff9aa6", "--glow": "rgba(240,40,70,.65)",
    "--sh-bg": f"linear-gradient(180deg,#e8283f 0 2px,transparent 2px),{SP_FINE} 50% 0/200% no-repeat,linear-gradient(180deg,rgba(255,255,255,.12),rgba(255,255,255,0) 50%),linear-gradient(180deg,#1d1a21,#0b0a0d)",
    "--sh-on": "linear-gradient(180deg,#ff5a6e 0 3px,transparent 3px),radial-gradient(120% 100% at 50% 0%,#e0213d,#7a0a1c)",
    "--tp-bg": f"{web_circle('#ffffff', .5, .07)} center/90% no-repeat,linear-gradient(180deg,rgba(255,255,255,.08),rgba(255,255,255,0) 40%),linear-gradient(90deg,transparent 30%,rgba(232,40,63,.9) 30% 70%,transparent 70%) 50% 100%/100% 2px no-repeat,linear-gradient(180deg,#17141a,#08070a)", "--tp-fg": "#ffffff",
    "--dp-bg": "linear-gradient(180deg,rgba(255,255,255,.10),rgba(255,255,255,0) 48%),linear-gradient(180deg,#1a171d,#0b0a0d)", "--arrow": "#ff4a60",
    "--fb-bg": "radial-gradient(120% 70% at 50% 0%,rgba(255,255,255,.16),rgba(255,255,255,0) 55%),radial-gradient(circle at 50% 60%,#1c181f,#070609)",
    "--ring": f"{web_circle('#ffffff', .5, .10)} center/100% no-repeat,radial-gradient(circle,#09080b 0 62%,rgba(232,40,63,.7) 64%,#09080b 66.5%)", "--ring-bd": "rgba(232,40,63,.35)",
    "--knob": "radial-gradient(circle at 42% 28%,#3a3540 0%,#18151b 55%,#060507 100%)",
    "--knob-on": "radial-gradient(circle at 42% 28%,#5a1822 0%,#2a0a10 55%,#0a0305 100%)",
    "--knob-deco": f"{U(spider_emblem())} center 48%/62% no-repeat",
    "--knob-bd": "rgba(232,40,63,.55)",
    "--fy": "#ff4a60", "--fbb": "#ff4a60", "--fa": "#ff4a60", "--fx": "#ff4a60",
    "--sym-fx": "drop-shadow(0 0 3px rgba(255,60,90,.75))",
    "--muted": "rgba(230,215,220,.7)", "--menu-bg": "rgba(8,6,9,.8)",
}, f"""
[data-th=spider] .shoulder{{letter-spacing:.24em}}
[data-th=spider] .ctl.on,[data-th=spider] .fb.on{{color:#fff}}
[data-th=spider] #deco .d1{{animation:sp-web 10s ease-in-out infinite alternate}}
@keyframes sp-web{{from{{opacity:.75}}to{{opacity:1}}}}
[data-th=spider] #deco .d2{{-webkit-mask:radial-gradient(80% 90% at 50% 50%,transparent 35%,#000 85%);mask:radial-gradient(80% 90% at 50% 50%,transparent 35%,#000 85%);opacity:.7}}
[data-th=spider] #deco .em{{width:min(40vh,40vw);height:min(40vh,40vw);margin:calc(min(40vh,40vw)/-2) 0 0 calc(min(40vh,40vw)/-2);filter:drop-shadow(0 0 24px rgba(232,40,63,.55));animation:sp-sense 4.2s ease-in-out infinite}}
@keyframes sp-sense{{0%,100%{{opacity:.42;transform:scale(1)}}6%{{opacity:.8;transform:scale(1.05)}}14%{{opacity:.48;transform:scale(1)}}}}
[data-th=spider] #deco .a1{{display:block;border:1px solid rgba(255,70,95,.55);box-shadow:0 0 22px rgba(232,40,63,.35),inset 0 0 22px rgba(232,40,63,.15);animation-duration:4.2s}}
[data-th=spider] #deco .a2{{display:block;border:1px solid rgba(255,255,255,.22);animation-duration:4.2s;animation-delay:.3s}}
[data-th=spider] #deco .a3{{display:block;background:{dots('#ff8a98', 22, .5, 1.3, 31, 420, .6)} 0 0/420px 420px;animation-duration:24s}}
[data-th=spider] .tp-brand{{letter-spacing:.48em;font-weight:700;color:#fff;text-shadow:0 0 14px rgba(232,40,63,.65)}}
[data-th=spider] .stick.live .ring{{box-shadow:0 0 calc(var(--k)*8) rgba(240,40,70,.6),inset 0 0 calc(var(--k)*6) rgba(0,0,0,.6)}}
""")


# ---------------- Iron-Man: dönen HUD, parlayan ark reaktörü
T("iron", {
    "--bg": "radial-gradient(60% 60% at 50% 48%,rgba(60,190,230,.16),transparent 65%),radial-gradient(80% 70% at 50% 0%,rgba(200,30,20,.30),transparent 65%),linear-gradient(160deg,#2a0d0b 0%,#140c0d 55%,#2a1608 100%)",
    "--deco1": f"{nano_plates()} center/cover no-repeat",
    "--deco2": f"{armor_seams()} center/cover no-repeat",
    "--deco3": f"{grain(.04)},radial-gradient(ellipse at center,transparent 55%,rgba(0,0,0,.5))",
    "--emblem": f"var(--pk-ironhelm,{E(em_reactor(), True)})", "--em-op": ".22",
    "--acc": "#e0352b", "--acc2": "#e0a94e",
    "--disp": "'Avenir Next','SF Pro Display','Segoe UI',sans-serif",
    "--c-bg": f"{brushed(.07)},linear-gradient(180deg,#c8251c 0%,#8a140e 46%,#5e0c08 52%,#7a110c 100%)",
    "--c-bd": "rgba(235,190,105,.7)", "--c-fg": "#fff4e2",
    "--c-sh": "inset 0 1px 0 rgba(255,215,180,.45),inset 0 -2px 6px rgba(0,0,0,.5),0 12px 28px rgba(0,0,0,.6)",
    "--c-on": f"{brushed(.07)},linear-gradient(180deg,#ff4436,#c01d14)", "--c-on-bd": "#9ff3ff", "--glow": "rgba(120,230,255,.75)",
    "--sh-bg": f"{brushed(.16)},linear-gradient(180deg,#f3d185 0%,#c99a48 46%,#946823 54%,#b8873f 100%)",
    "--tp-bg": f"{HEX} 0 0/12px 20.8px,linear-gradient(180deg,rgba(14,40,52,.95),rgba(6,14,20,.97))", "--tp-fg": "#9ff3ff",
    "--dp-bg": f"{brushed(.06)},linear-gradient(180deg,#3a2c2a,#1c1515)", "--arrow": "#9ff3ff",
    "--fb-bg": f"{brushed(.05)},radial-gradient(circle at 50% 35%,#3a2a2a,#170f10)",
    "--ring": "radial-gradient(circle,#140d0e 0 70%,transparent 70.5%),repeating-conic-gradient(rgba(150,240,255,.45) 0 1.4deg,transparent 1.4deg 10deg),#100b0c", "--ring-bd": "rgba(235,190,105,.6)",
    "--knob": "radial-gradient(circle,#effdff 0 8%,#9af0ff 14%,#2aa3c4 25%,#0c394b 37%,#1d1f25 50%,#2c2e35 100%)",
    "--knob-on": "radial-gradient(circle,#fff 0 12%,#c2f8ff 20%,#46c9ec 32%,#0f4a61 46%,#1d1f25 58%)",
    "--knob-deco": "repeating-conic-gradient(from 8deg,rgba(150,240,255,.7) 0 10deg,transparent 10deg 30deg)",
    "--knob-bd": "rgba(235,190,105,.8)",
    "--fy": "#9ff3ff", "--fbb": "#9ff3ff", "--fa": "#9ff3ff", "--fx": "#9ff3ff",
    "--sym-fx": "drop-shadow(0 0 3px rgba(120,230,255,.9))",
    "--muted": "rgba(240,205,150,.8)", "--menu-bg": "rgba(20,8,6,.72)",
}, f"""
[data-th=iron] .shoulder{{color:#3a1d05;text-shadow:0 1px 0 rgba(255,240,200,.5)}}
[data-th=iron] .shoulder.on{{color:#fff;text-shadow:none}}
[data-th=iron] .fb{{border-color:rgba(235,190,105,.75)}}
[data-th=iron] .knob i{{-webkit-mask:radial-gradient(circle,transparent 50%,#000 51% 63%,transparent 64%);mask:radial-gradient(circle,transparent 50%,#000 51% 63%,transparent 64%);animation:tp-spin 6s linear infinite}}
[data-th=iron] .ring{{box-shadow:0 0 calc(var(--k)*5) rgba(120,230,255,.25),inset 0 0 calc(var(--k)*6) rgba(0,0,0,.5)}}
[data-th=iron] #deco .d1{{-webkit-mask:radial-gradient(70% 80% at 50% 50%,#000 10%,rgba(0,0,0,.35) 70%);mask:radial-gradient(70% 80% at 50% 50%,#000 10%,rgba(0,0,0,.35) 70%);animation:iron-heat 5s ease-in-out infinite}}
@keyframes iron-heat{{0%,100%{{opacity:.75}}50%{{opacity:1}}}}
[data-th=iron] #deco .d2{{opacity:.45}}
body.pk-ironhelm[data-th=iron] #deco .em{{filter:drop-shadow(0 0 24px rgba(120,230,255,.35));width:min(40vh,40vw);height:min(52vh,52vw);margin:calc(min(52vh,52vw)/-2) 0 0 calc(min(40vh,40vw)/-2)}}
[data-th=iron] #deco .a1{{display:block;left:50%;top:52%;width:120vh;height:120vh;margin:-60vh 0 0 -60vh;background:{iron_hud()} center/contain no-repeat;opacity:.55;animation:tp-spin 60s linear infinite}}
[data-th=iron] #deco .a2{{display:block;left:50%;top:52%;width:80vh;height:80vh;margin:-40vh 0 0 -40vh;border-radius:50%;border:2px dashed rgba(140,235,255,.25);animation:tp-spinr 24s linear infinite}}
[data-th=iron] #deco .a3{{display:block;background:linear-gradient(180deg,transparent 0 46%,rgba(140,235,255,.12) 50%,transparent 54% 100%);inset:-50% 0;animation:tp-scan 5s linear infinite}}
@keyframes tp-scan{{from{{transform:translate3d(0,-30%,0)}}to{{transform:translate3d(0,30%,0)}}}}
[data-th=iron] #deco .em{{animation:tp-breathe 2.6s ease-in-out infinite}}
[data-th=iron] .tp-brand{{letter-spacing:.42em;font-weight:500;text-shadow:0 0 8px rgba(120,230,255,.6)}}
""")

# ---------------- Hulk: gama enerjisi, yükselen parçacıklar
T("hulk", {
    "--bg": "radial-gradient(75% 60% at 50% 118%,rgba(110,255,60,.38),transparent 65%),radial-gradient(55% 55% at 0% 0%,rgba(110,45,160,.45),transparent 62%),radial-gradient(50% 50% at 100% 0%,rgba(40,110,30,.5),transparent 60%),linear-gradient(180deg,#0f1a0d,#071007)",
    "--deco1": f"{cracks(.55, .35, 3, .9, 9)} center/cover no-repeat",
    "--deco2": f"{gamma_dots(40, .7, 1.8)} center/cover no-repeat",
    "--deco3": f"{grain(.05, False)},radial-gradient(ellipse at center,transparent 55%,rgba(20,0,30,.45))",
    "--emblem": f"var(--pk-hulkfist,{E(em_gamma(), True)})", "--em-op": ".16",
    "--acc": "#62d62f", "--acc2": "#8a45c4",
    "--disp": "'Avenir Next Condensed','Avenir Next','Segoe UI',sans-serif",
    "--c-bg": f"{grain(.10, False, 1.2, 90)},linear-gradient(180deg,rgba(255,255,255,.10),transparent 45%),linear-gradient(180deg,#3f7a22,#1d3d10)",
    "--c-bd": "rgba(170,255,110,.3)", "--c-fg": "#efffe2",
    "--c-sh": "inset 0 1px 0 rgba(210,255,170,.2),inset 0 -2px 5px rgba(0,0,0,.45),0 12px 26px rgba(0,0,0,.55)",
    "--c-on": f"{grain(.10, False, 1.2, 90)},linear-gradient(180deg,#7bd43f,#3f7a22)", "--c-on-bd": "#d4ffae", "--glow": "rgba(150,255,70,.7)",
    "--sh-bg": f"{grain(.10, False, 1.2, 90)},linear-gradient(180deg,rgba(255,255,255,.1),transparent 50%),linear-gradient(180deg,#5d2a86,#2e1245)",
    "--tp-bg": f"{cracks(.5, .35, 2, .7, 5)} center/180% no-repeat,linear-gradient(180deg,#2c1640,#160a22)", "--tp-fg": "#b9ff7a",
    "--dp-bg": f"{grain(.10, False, 1.2, 90)},linear-gradient(180deg,#345f1d,#18300d)",
    "--fb-bg": f"{grain(.08, False, 1.2, 90)},radial-gradient(circle at 50% 35%,#2f4f20,#12210c)",
    "--ring": f"{cracks(.5, .4, 2, .8, 5)} center/240% no-repeat,radial-gradient(circle,#132510,#0a1408)", "--ring-bd": "rgba(140,70,200,.6)",
    "--knob": f"{VEINS} center/100% no-repeat,radial-gradient(circle at 50% 30%,#6fbf38,#2c5e15 72%)",
    "--knob-on": f"{VEINS} center/100% no-repeat,radial-gradient(circle at 50% 30%,#a8f060,#4c9a20 72%)",
    "--knob-bd": "rgba(140,70,200,.7)",
    "--fy": "#b8ff6e", "--fbb": "#ffb060", "--fa": "#7ff5d2", "--fx": "#d3a6ff",
    "--sym-fx": "drop-shadow(0 0 3px currentColor)",
    "--muted": "rgba(185,230,160,.8)", "--menu-bg": "rgba(10,18,6,.72)",
}, f"""
[data-th=hulk] #deco .d1{{animation:tp-pulse 3s ease-in-out infinite}}
[data-th=hulk] #deco .a1{{display:block;background:{dots('#b6ff5a', 46, .8, 2.6, 7)} 0 0/420px 420px;animation-duration:11s}}
[data-th=hulk] #deco .a2{{display:block;inset:auto 0 0 0;height:55%;background:radial-gradient(60% 90% at 50% 100%,rgba(140,255,60,.35),transparent 70%);animation:tp-flicker 2.4s ease-in-out infinite}}
[data-th=hulk] .ctl.on{{transform:scale(.9)}}
[data-th=hulk] .shoulder,[data-th=hulk] .tp-brand{{letter-spacing:.2em}}
[data-th=hulk] .stick.live .ring{{box-shadow:0 0 calc(var(--k)*8) rgba(150,255,70,.6),inset 0 0 calc(var(--k)*6) rgba(0,0,0,.5)}}
""")

# ---------------- Thor: sık ve canlı şimşek, fırtına, rünler
T("thor", {
    "--bg": "radial-gradient(55% 45% at 70% 12%,rgba(130,170,255,.30),transparent 65%),radial-gradient(45% 40% at 18% 25%,rgba(90,120,200,.24),transparent 62%),linear-gradient(180deg,#16203a 0%,#0c1222 60%,#070a14 100%)",
    "--deco1": "radial-gradient(30% 20% at 22% 16%,rgba(200,215,245,.13),transparent 70%),radial-gradient(34% 18% at 56% 9%,rgba(200,215,245,.11),transparent 70%),radial-gradient(26% 16% at 86% 28%,rgba(200,215,245,.10),transparent 70%),radial-gradient(40% 22% at 40% 30%,rgba(160,180,230,.08),transparent 70%)",
    "--deco2": "none",
    "--deco3": f"{rune_band('#e3c27a', .35)} center bottom/100% 18px no-repeat,{grain(.04)}",
    "--emblem": U(mjolnir()), "--em-op": ".36",
    "--acc": "#7fb2ff", "--acc2": "#c0262e",
    "--disp": "'Optima','Avenir Next','Segoe UI',serif",
    "--c-bg": f"{brushed(.10)},linear-gradient(180deg,rgba(255,255,255,.10),transparent 50%),linear-gradient(180deg,#4a5368,#272d3c)",
    "--c-bd": "rgba(210,225,250,.2)", "--c-fg": "#f2f6ff",
    "--c-sh": "inset 0 1px 0 rgba(235,245,255,.22),inset 0 -2px 5px rgba(0,0,0,.45),0 12px 28px rgba(0,0,0,.5)",
    "--c-on": f"{brushed(.10)},linear-gradient(180deg,#6f8fd0,#3d4f78)", "--c-on-bd": "#cfe4ff", "--glow": "rgba(140,195,255,.8)",
    "--sh-bg": f"{grain(.07, False, 1.1, 90)},radial-gradient(120% 90% at 50% 0%,#b0232c,#5e0c13)",
    "--tp-bg": f"{rune_band('#e3c27a', .55)} center/86% 34% no-repeat,linear-gradient(180deg,#26304a,#131a2a)", "--tp-fg": "#f0d79c",
    "--dp-bg": f"{brushed(.10)},linear-gradient(180deg,#4a5368,#272d3c)", "--arrow": "#dbe6fa",
    "--fb-bg": f"{brushed(.06)},radial-gradient(circle at 50% 35%,#3a4560,#182030)",
    "--ring": f"{rune_ring('#e3c27a', .7)} center/100% no-repeat,radial-gradient(circle,#0f1524,#1a2236)", "--ring-bd": "rgba(227,194,122,.4)",
    "--knob": "radial-gradient(circle at 42% 30%,#ffffff 0%,#c3cbd8 38%,#77819a 75%,#4c5468 100%)",
    "--knob-on": "radial-gradient(circle at 42% 30%,#ffffff 0%,#d8e8ff 38%,#86a8e0 75%,#56688f 100%)",
    "--knob-deco": "repeating-conic-gradient(rgba(30,40,60,.22) 0 2deg,transparent 2deg 22.5deg)",
    "--knob-bd": "rgba(227,194,122,.7)",
    "--fy": "#f0cf7f", "--fbb": "#ff6b62", "--fa": "#9fd0ff", "--fx": "#dde3f0",
    "--sym-fx": "drop-shadow(0 0 2px currentColor)",
    "--muted": "rgba(190,205,235,.75)", "--menu-bg": "rgba(8,12,24,.7)",
}, f"""
[data-th=thor] .shoulder{{color:#fff}}
[data-th=thor] #deco .d1{{animation:tp-drift 18s ease-in-out infinite alternate}}
[data-th=thor] #deco .a1{{display:block;inset:0;background:{lightning(.9, 1, 1.8, 8)} center/cover no-repeat;opacity:0;animation:tp-flash 3.4s linear infinite}}
[data-th=thor] #deco .a2{{display:block;inset:0;background:{lightning(.8, .9, 1.4, 7).replace('%3Csvg', '%3Csvg', 1)} center/cover no-repeat;transform:scaleX(-1);opacity:0;animation:tp-flash2 4.7s linear 1.3s infinite}}
@keyframes tp-flash2{{0%,100%{{opacity:0}}2%{{opacity:.9}}4%{{opacity:.1}}6%{{opacity:.7}}9%{{opacity:0}}}}
[data-th=thor] #deco .a3{{display:block;inset:0;background:rgba(180,210,255,.10);opacity:0;animation:tp-flash 3.4s linear infinite}}
[data-th=thor] #deco .a4{{display:block;background:{dots('#cfe6ff', 26, .6, 1.6, 9)} 0 0/420px 420px;animation-duration:9s}}
[data-th=thor] #deco .em{{top:50%;width:40vh;height:60vh;margin:-30vh 0 0 -20vh;transform:rotate(-8deg);animation:tp-thor-em 3.4s linear infinite;filter:drop-shadow(0 0 14px rgba(140,200,255,.35))}}
@keyframes tp-thor-em{{0%,100%{{opacity:var(--em-op);filter:drop-shadow(0 0 14px rgba(140,200,255,.35))}}2%{{opacity:.62;filter:drop-shadow(0 0 30px rgba(170,220,255,.9))}}5%{{opacity:.42}}7%{{opacity:.56}}14%{{opacity:var(--em-op);filter:drop-shadow(0 0 14px rgba(140,200,255,.35))}}}}
[data-th=thor] .stick.live .ring{{box-shadow:0 0 calc(var(--k)*9) rgba(140,200,255,.85),inset 0 0 calc(var(--k)*6) rgba(140,200,255,.35)}}
[data-th=thor] .tp-brand{{letter-spacing:.38em;font-weight:500;text-shadow:0 0 8px rgba(240,215,156,.5)}}
""")

# ---------------- Batman: ay ışığında Gotham, gezen ışıklar, uçan yarasalar
T("batman", {
    "--bg": "radial-gradient(60% 70% at 50% 120%,rgba(255,190,90,.22),transparent 65%),radial-gradient(45% 50% at 24% 22%,rgba(170,190,255,.18),transparent 70%),linear-gradient(180deg,#141a2e 0%,#0b0e1a 60%,#07080e 100%)",
    "--deco1": f"{skyline('#1a2034', '#0c0f18', .9)} center bottom/100% 55% no-repeat",
    "--deco2": "radial-gradient(circle at 24% 26%,rgba(255,252,240,.95) 0 2.2%,rgba(240,240,230,.35) 2.6%,rgba(200,210,240,.10) 5%,transparent 12%)",
    "--deco3": f"{grain(.04)},linear-gradient(180deg,transparent 55%,rgba(40,48,80,.35) 80%,transparent)",
    "--emblem": "var(--pk-batman,none)", "--em-op": ".0",
    "--acc": "#f2c14e", "--acc2": "#6b5524",
    "--disp": "'Avenir Next Condensed','Avenir Next','Segoe UI',sans-serif",
    "--c-bg": f"linear-gradient(180deg,rgba(255,255,255,.09),rgba(0,0,0,.2)),{carbon(.42)}",
    "--c-bd": "rgba(242,193,78,.45)", "--c-fg": "#f2c14e",
    "--c-sh": "inset 0 1px 0 rgba(255,255,255,.08),inset 0 -2px 4px rgba(0,0,0,.6),0 14px 30px rgba(0,0,0,.65)",
    "--c-on": "linear-gradient(180deg,#ffd76a,#c9971f)", "--c-on-bd": "#fff1c2", "--glow": "rgba(242,193,78,.6)",
    "--sh-bg": f"linear-gradient(180deg,rgba(255,255,255,.10),rgba(0,0,0,.25)),{carbon(.42)}",
    "--tp-bg": f"linear-gradient(180deg,rgba(255,255,255,.07),rgba(0,0,0,.3)),{carbon(.42)}", "--tp-fg": "#f2c14e",
    "--dp-bg": f"linear-gradient(180deg,rgba(255,255,255,.08),rgba(0,0,0,.2)),{carbon(.42)}", "--arrow": "#f2c14e",
    "--fb-bg": "radial-gradient(circle at 50% 30%,#2a2c34,#0f1014)",
    "--ring": "radial-gradient(circle,#0c0d12 0 66%,rgba(242,193,78,.35) 67%,#0c0d12 68.5%)", "--ring-bd": "rgba(242,193,78,.35)",
    "--knob": f"radial-gradient(circle at 45% 25%,rgba(255,255,255,.14),transparent 55%),{carbon(.3)}",
    "--knob-on": f"radial-gradient(circle at 45% 25%,rgba(255,215,110,.4),transparent 60%),{carbon(.3)}",
    "--knob-deco": "radial-gradient(circle,transparent 64%,rgba(242,193,78,.6) 66%,transparent 68%)",
    "--knob-bd": "rgba(242,193,78,.6)",
    "--fy": "#f2c14e", "--fbb": "#f2c14e", "--fa": "#f2c14e", "--fx": "#f2c14e",
    "--sym-fx": "drop-shadow(0 0 2px rgba(242,193,78,.6))",
    "--muted": "rgba(205,190,150,.8)", "--menu-bg": "rgba(6,6,10,.75)",
}, f"""
[data-th=batman] .ctl.on{{color:#141414}}
[data-th=batman] .fb{{border-color:rgba(242,193,78,.55)}}
[data-th=batman] .fb.on{{color:#141414;filter:none}}
[data-th=batman] #deco .a1{{display:block;left:18%;bottom:0;width:26%;height:130%;transform-origin:50% 100%;background:{beam('rgba(255,235,170,.13)')};animation:tp-beamL 9s ease-in-out infinite}}
[data-th=batman] #deco .a2{{display:block;left:58%;bottom:0;width:26%;height:130%;transform-origin:50% 100%;background:{beam('rgba(200,215,255,.10)')};animation:tp-beamR 11s ease-in-out infinite}}
[data-th=batman] #deco .a3{{display:block;inset:0;background:{U(flapping_bats())} center/cover no-repeat;animation:tp-fly 16s linear infinite}}
[data-th=batman] #deco .a4{{display:block;top:-260px;bottom:-260px;left:-80px;right:-80px;background:repeating-linear-gradient(100deg,transparent 0 9px,rgba(190,205,240,.05) 9px 10px);animation:tp-rain .5s linear infinite}}
[data-th=batman] .tp-brand{{letter-spacing:.5em;font-weight:500}}
body.pk-batman[data-th=batman] #deco .d2{{background:radial-gradient(circle at 24% 26%,rgba(255,250,225,.55) 0 7%,rgba(255,230,150,.18) 10%,transparent 20%)}}
[data-th=batman] #deco .em{{display:block;left:24%;top:26%;width:22vh;height:12.5vh;margin:-6.25vh 0 0 -11vh;opacity:.0;background:var(--pk-batman,none) center/contain no-repeat;animation:bat-signal 6s ease-in-out infinite}}
body.pk-batman[data-th=batman] #deco .em{{opacity:.85}}
@keyframes bat-signal{{0%,100%{{transform:scale(1)}}50%{{transform:scale(1.05)}}}}
""")

# ---------------- Barbie: modern pembe, inci cam tuşlar, yükselen kalpler, ışıltı
T("barbie", {
    "--bg": "radial-gradient(60% 60% at 15% 0%,rgba(255,170,220,.85),transparent 60%),radial-gradient(60% 70% at 100% 100%,rgba(160,60,255,.65),transparent 65%),linear-gradient(140deg,#ff4fa8 0%,#e3197f 45%,#a8158a 100%)",
    "--deco1": f"{glitter(.85)},{sparkles(22, .55, .9)} center/cover no-repeat",
    "--deco2": "radial-gradient(40% 40% at 70% 30%,rgba(255,255,255,.25),transparent 70%)",
    "--deco3": f"{grain(.035)}",
    "--emblem": "var(--pk-barbie,none)", "--em-op": ".9",
    "--acc": "#ff3d9a", "--acc2": "#a855f7",
    "--disp": "'Avenir Next','SF Pro Display','Segoe UI',sans-serif",
    "--c-bg": "linear-gradient(180deg,rgba(255,255,255,.55),rgba(255,255,255,.12) 55%,rgba(255,255,255,.22)),rgba(255,230,245,.28)",
    "--c-bd": "rgba(255,255,255,.75)", "--c-fg": "#fff",
    "--c-sh": "inset 0 1px 0 rgba(255,255,255,.9),inset 0 -3px 8px rgba(180,0,90,.25),0 10px 24px rgba(120,0,70,.35)",
    "--c-on": "linear-gradient(180deg,#ffffff,#ffd3ea)", "--c-on-bd": "#fff", "--glow": "rgba(255,255,255,.9)",
    "--sh-bg": "linear-gradient(180deg,rgba(255,255,255,.65),rgba(255,255,255,.18) 60%),rgba(255,120,190,.35)",
    "--tp-bg": f"{glitter(.7, 120, '#fff')},linear-gradient(180deg,rgba(255,255,255,.5),rgba(255,255,255,.12) 60%),rgba(255,140,200,.3)", "--tp-fg": "#fff",
    "--dp-bg": "linear-gradient(180deg,rgba(255,255,255,.55),rgba(255,255,255,.15) 60%),rgba(255,230,245,.3)", "--arrow": "#fff",
    "--fb-bg": "radial-gradient(circle at 38% 28%,#ffffff 0%,#fff2f8 35%,#ffd0e6 75%,#f7a9cf 100%)",
    "--ring": "radial-gradient(circle,rgba(255,255,255,.10) 0 60%,rgba(255,255,255,.55) 66%,rgba(255,255,255,.12) 70%)", "--ring-bd": "rgba(255,255,255,.7)",
    "--knob": "radial-gradient(circle at 38% 28%,#ffffff 0 14%,#fff0f7 36%,#ffc6e2 70%,#f490c2 100%)",
    "--knob-on": "radial-gradient(circle at 38% 28%,#ffffff 0 14%,#ff9fd0 50%,#e3197f 100%)",
    "--knob-bd": "#fff",
    "--fy": "#e3197f", "--fbb": "#9b3ff0", "--fa": "#14b3c9", "--fx": "#ff5aa8",
    "--muted": "rgba(255,240,248,.95)", "--menu-bg": "rgba(120,0,70,.35)",
}, f"""
[data-th=barbie] .ctl{{text-shadow:0 1px 3px rgba(160,0,90,.45)}}
[data-th=barbie] .ctl.on{{color:#e3197f;text-shadow:none}}
[data-th=barbie] .fb{{text-shadow:none}}
[data-th=barbie] .thumb,[data-th=barbie] .home,[data-th=barbie] .small svg{{color:#fff}}
[data-th=barbie] #deco .d1{{animation:tp-pulse 2.6s ease-in-out infinite}}
body.pk-barbie[data-th=barbie] #deco .em{{top:50%;width:min(54vw,100vh);height:min(22vw,40vh);margin:calc(min(22vw,40vh)/-2) 0 0 calc(min(54vw,100vh)/-2);background:linear-gradient(180deg,#ffffff,#ffe3f1);-webkit-mask:var(--pk-barbie) center/contain no-repeat;mask:var(--pk-barbie) center/contain no-repeat;filter:drop-shadow(0 3px 0 rgba(180,0,100,.35)) drop-shadow(0 0 22px rgba(255,255,255,.55));animation:bb-glow 4s ease-in-out infinite}}
@keyframes bb-glow{{0%,100%{{opacity:.58;transform:scale(1)}}50%{{opacity:.7;transform:scale(1.03)}}}}
[data-th=barbie] #deco .a1{{display:block;background:{hearts()} 0 0/420px 420px;animation-duration:18s}}
[data-th=barbie] #deco .a2{{display:block}}
[data-th=barbie] .tp-brand{{letter-spacing:.34em;font-weight:600;text-shadow:0 0 10px rgba(255,255,255,.6)}}
[data-th=barbie] .knob{{box-shadow:0 calc(var(--k)*2) calc(var(--k)*5) rgba(120,0,70,.4),inset 0 1px 0 #fff}}
""")

# ---------------- Beşiktaş (v6.2): simetrik siyah-beyaz, heraldik Kara Kartal, uçan kartal, stadyum ışıkları
T("bjk", {
    "--bg": "radial-gradient(60% 70% at 50% 50%,rgba(255,255,255,.09),transparent 70%),repeating-linear-gradient(90deg,#0a0a0c 0 calc(100%/16),#131316 calc(100%/16) calc(100%/8))",
    "--deco1": "radial-gradient(40% 60% at 50% 0%,rgba(255,255,255,.10),transparent 70%)",
    "--deco2": f"{grain(.05)}",
    "--deco3": "radial-gradient(ellipse at center,transparent 48%,rgba(0,0,0,.72))",
    "--emblem": "var(--pk-bjk,none)", "--em-op": ".24",
    "--acc": "#e8e8ec", "--acc2": "#8b8b96",
    "--disp": "'Avenir Next Condensed','Avenir Next','Segoe UI',sans-serif",
    "--c-bg": "linear-gradient(180deg,rgba(255,255,255,.13),rgba(255,255,255,0) 50%),linear-gradient(180deg,#1d1d21,#08080a)",
    "--c-bd": "rgba(255,255,255,.42)", "--c-fg": "#ffffff",
    "--c-sh": "inset 0 1px 0 rgba(255,255,255,.25),inset 0 -2px 5px rgba(0,0,0,.6),0 12px 26px rgba(0,0,0,.6)",
    "--c-on": "linear-gradient(180deg,#ffffff,#d6d6dc)", "--c-on-bd": "#fff", "--glow": "rgba(255,255,255,.7)",
    "--sh-bg": "linear-gradient(90deg,#0b0b0d 0 5px,transparent 5px 9px,#0b0b0d 9px 11px,transparent 11px calc(100% - 11px),#0b0b0d calc(100% - 11px) calc(100% - 9px),transparent calc(100% - 9px) calc(100% - 5px),#0b0b0d calc(100% - 5px)),linear-gradient(180deg,#ffffff 0%,#e8e8ed 55%,#bdbdc6 100%)",
    "--sh-on": "linear-gradient(180deg,#d9d9df,#a9a9b3)",
    "--tp-bg": "linear-gradient(180deg,rgba(255,255,255,.14),rgba(255,255,255,0) 50%),linear-gradient(90deg,transparent 0 40%,rgba(255,255,255,.07) 40% 60%,transparent 60%),linear-gradient(180deg,#16161a,#060607)", "--tp-fg": "#ffffff",
    "--dp-bg": "linear-gradient(180deg,rgba(255,255,255,.12),rgba(255,255,255,0) 50%),linear-gradient(180deg,#1c1c20,#08080a)", "--arrow": "#fff",
    "--fb-bg": "radial-gradient(120% 70% at 50% 0%,rgba(255,255,255,.18),rgba(255,255,255,0) 55%),radial-gradient(circle at 50% 60%,#222227,#060607)",
    "--ring": "radial-gradient(circle,#09090b 0 62%,rgba(255,255,255,.75) 64%,#09090b 66.5%)", "--ring-bd": "rgba(255,255,255,.35)",
    "--knob": "radial-gradient(circle at 45% 28%,#ffffff 0%,#e4e4ea 45%,#9a9aa4 100%)",
    "--knob-on": "radial-gradient(circle at 45% 28%,#ffffff 0%,#f2f2f6 50%,#c8c8d0 100%)",
    "--knob-deco": "var(--pk-bjk,none) center/60% no-repeat",
    "--knob-bd": "#fff",
    "--fy": "#ffffff", "--fbb": "#ffffff", "--fa": "#ffffff", "--fx": "#ffffff",
    "--sym-fx": "drop-shadow(0 0 2px rgba(255,255,255,.6))",
    "--muted": "rgba(230,230,236,.8)", "--menu-bg": "rgba(0,0,0,.6)",
}, """
[data-th=bjk] .shoulder,[data-th=bjk] .shoulder.on,[data-th=bjk] .ctl.on,[data-th=bjk] .fb.on{color:#0b0b0d}
[data-th=bjk] .fb{border-color:rgba(255,255,255,.6)}
[data-th=bjk] #deco .em{width:min(32vh,32vw);height:min(32vh,32vw);margin:calc(min(32vh,32vw)/-2) 0 0 calc(min(32vh,32vw)/-2);filter:drop-shadow(0 0 18px rgba(255,255,255,.25))}
body.pk-bjkeagle[data-th=bjk] #deco .a1{display:block;left:50%;top:50%;width:min(150vh,96vw);height:min(92vh,60vw);margin:calc(min(92vh,60vw)/-2) 0 0 calc(min(150vh,96vw)/-2);
  background:linear-gradient(180deg,#ffffff,#9a9aa6);-webkit-mask:var(--pk-bjkeagle) center/contain no-repeat;mask:var(--pk-bjkeagle) center/contain no-repeat;opacity:.13;animation:bj-wing 6s ease-in-out infinite;transform-origin:50% 60%}
@keyframes bj-wing{0%,100%{transform:scale(1,1)}50%{transform:scale(1.05,.97)}}
[data-th=bjk] #deco .a2{display:block;background:""" + dots('#ffffff', 30, .5, 1.5, 11, 420, .55) + """ 0 0/420px 420px;animation-duration:18s}
[data-th=bjk] #deco .d1{background:linear-gradient(90deg,transparent 0 calc(50% - 30vw),rgba(255,255,255,.05) calc(50% - 30vw) calc(50% - 30vw + 1px),transparent 0 calc(50% + 30vw),rgba(255,255,255,.05) calc(50% + 30vw) calc(50% + 30vw + 1px),transparent 0),radial-gradient(40% 60% at 50% 0%,rgba(255,255,255,.10),transparent 70%);animation:tp-pulse 5s ease-in-out infinite}
[data-th=bjk] #deco .a3{display:block;left:2%;bottom:0;width:34%;height:130%;transform-origin:50% 100%;background:""" + beam('rgba(255,255,255,.09)') + """;animation:tp-beamL 8s ease-in-out infinite}
[data-th=bjk] #deco .a4{display:block;left:auto;right:2%;bottom:0;width:34%;height:130%;transform-origin:50% 100%;background:""" + beam('rgba(255,255,255,.09)') + """;animation:tp-beamR 8s ease-in-out infinite}
[data-th=bjk] .tp-brand{letter-spacing:.42em;font-weight:700}
[data-th=bjk] .stick.live .ring{box-shadow:0 0 calc(var(--k)*8) rgba(255,255,255,.55),inset 0 0 calc(var(--k)*6) rgba(0,0,0,.6)}
""")

# ---------------- Fenerbahçe: lacivert-sarı çubuklu, Sarı Kanarya
T("fb", {
    "--bg": f"radial-gradient(70% 70% at 50% 45%,rgba(255,210,31,.16),transparent 70%),{stripes('#0b1f4b', '#0e2659', 34)}",
    "--deco1": "repeating-linear-gradient(90deg,transparent 0 62px,rgba(255,210,31,.10) 62px 68px)",
    "--deco2": f"{grain(.045)}",
    "--deco3": "radial-gradient(ellipse at center,transparent 50%,rgba(0,8,30,.6))",
    "--emblem": "var(--pk-fb,none)", "--em-op": ".2",
    "--acc": "#ffd21f", "--acc2": "#1e47a8",
    "--disp": "'Avenir Next','SF Pro Display','Segoe UI',sans-serif",
    "--c-bg": "linear-gradient(180deg,rgba(255,255,255,.14),rgba(255,255,255,0) 50%),linear-gradient(180deg,#183a86,#0a1c48)",
    "--c-bd": "rgba(255,210,31,.6)", "--c-fg": "#ffd21f",
    "--c-sh": "inset 0 1px 0 rgba(255,255,255,.22),inset 0 -2px 5px rgba(0,0,0,.45),0 12px 26px rgba(0,0,20,.55)",
    "--c-on": "linear-gradient(180deg,#ffe066,#f2b705)", "--c-on-bd": "#fff4b8", "--glow": "rgba(255,210,31,.7)",
    "--sh-bg": "linear-gradient(180deg,#ffe46b 0%,#ffd21f 50%,#e0ae00 100%)",
    "--tp-bg": "linear-gradient(180deg,rgba(255,255,255,.14),rgba(255,255,255,0) 50%),linear-gradient(90deg,transparent 0 8%,rgba(255,210,31,.9) 8% 9.5%,transparent 9.5% 90.5%,rgba(255,210,31,.9) 90.5% 92%,transparent 92%),linear-gradient(180deg,#183a86,#0a1c48)", "--tp-fg": "#ffffff",
    "--dp-bg": "linear-gradient(180deg,rgba(255,255,255,.14),rgba(255,255,255,0) 50%),linear-gradient(180deg,#183a86,#0a1c48)", "--arrow": "#ffd21f",
    "--fb-bg": "radial-gradient(circle at 50% 30%,#1d438f,#0a1a40)",
    "--ring": "radial-gradient(circle,#081638 0 64%,rgba(255,210,31,.45) 66%,#081638 69%)", "--ring-bd": "rgba(255,210,31,.5)",
    "--knob": "radial-gradient(circle at 45% 28%,#fff3a6 0%,#ffd21f 45%,#d39d00 100%)",
    "--knob-on": "radial-gradient(circle at 45% 28%,#ffffff 0%,#ffe680 50%,#ffc400 100%)",
    "--knob-deco": "var(--pk-fb,none) center/66% no-repeat",
    "--knob-bd": "#0b1f4b",
    "--fy": "#ffd21f", "--fbb": "#ffd21f", "--fa": "#ffd21f", "--fx": "#ffd21f",
    "--sym-fx": "drop-shadow(0 0 2px rgba(255,210,31,.7))",
    "--muted": "rgba(255,232,140,.85)", "--menu-bg": "rgba(4,14,40,.7)",
}, """
[data-th=fb] .shoulder{color:#0b1f4b}
[data-th=fb] .ctl.on{color:#0b1f4b}
[data-th=fb] .fb.on{color:#0b1f4b}
[data-th=fb] .tp-brand{text-shadow:0 1px 3px rgba(0,0,0,.7)}
[data-th=fb] #deco .d1{animation:tp-drift 7s ease-in-out infinite alternate}
[data-th=fb] #deco .a1{display:block;background:""" + dots('#ffd21f', 44, .8, 2.4, 13) + """ 0 0/420px 420px;animation-duration:12s}
[data-th=fb] #deco .a2{display:block}
[data-th=fb] #deco .a3{display:block;border:2px solid rgba(255,210,31,.35);box-shadow:0 0 30px rgba(255,210,31,.25)}
[data-th=fb] .stick.live .ring{box-shadow:0 0 calc(var(--k)*8) rgba(255,210,31,.6),inset 0 0 calc(var(--k)*6) rgba(0,0,0,.5)}
""")

# ---------------- Galatasaray (v6.3, premium): koyu kırmızı saten, altın çerçeveli cam tuşlar, altın omuzlar, canlı ışık
T("gs", {
    "--bg": "radial-gradient(70% 70% at 50% 45%,rgba(253,185,18,.14),transparent 70%),linear-gradient(90deg,rgba(253,185,18,.06) 0 50%,rgba(200,16,46,.10) 50%),repeating-linear-gradient(90deg,#2a0610 0 calc(100%/16),#33081a calc(100%/16) calc(100%/8))",
    "--deco1": "linear-gradient(90deg,transparent 0 calc(50% - 1px),rgba(253,185,18,.30) calc(50% - 1px) calc(50% + 1px),transparent calc(50% + 1px))",
    "--deco2": f"{grain(.045)}",
    "--deco3": "radial-gradient(ellipse at center,transparent 48%,rgba(14,0,4,.72))",
    "--emblem": "var(--pk-gs,none)", "--em-op": ".22",
    "--acc": "#fdb912", "--acc2": "#c8102e",
    "--disp": "'Avenir Next','SF Pro Display','Segoe UI',sans-serif",
    "--c-bg": "linear-gradient(180deg,rgba(255,255,255,.14),rgba(255,255,255,0) 50%),linear-gradient(180deg,#7a1024,#3a0612)",
    "--c-bd": "rgba(253,185,18,.65)", "--c-fg": "#ffd35a",
    "--c-sh": "inset 0 1px 0 rgba(255,220,160,.3),inset 0 -2px 5px rgba(0,0,0,.45),0 12px 26px rgba(20,0,5,.6)",
    "--c-on": "linear-gradient(180deg,#ffe07a,#f2b705)", "--c-on-bd": "#fff4c8", "--glow": "rgba(255,200,40,.7)",
    "--sh-bg": f"{brushed(.12)},linear-gradient(180deg,#ffe48a 0%,#fdb912 50%,#c98a00 100%)",
    "--sh-on": "linear-gradient(180deg,#fff2b8,#ffd34d)",
    "--tp-bg": "linear-gradient(180deg,rgba(255,255,255,.14),rgba(255,255,255,0) 50%),linear-gradient(90deg,transparent 0 8%,rgba(253,185,18,.9) 8% 9.5%,transparent 9.5% 90.5%,rgba(253,185,18,.9) 90.5% 92%,transparent 92%),linear-gradient(180deg,#7a1024,#3a0612)", "--tp-fg": "#ffffff",
    "--dp-bg": "linear-gradient(180deg,rgba(255,255,255,.14),rgba(255,255,255,0) 50%),linear-gradient(180deg,#7a1024,#3a0612)", "--arrow": "#ffd35a",
    "--fb-bg": "radial-gradient(circle at 50% 30%,#8a1429,#3a0612)",
    "--ring": "radial-gradient(circle,#2a0610 0 64%,rgba(253,185,18,.55) 66%,#2a0610 69%)", "--ring-bd": "rgba(253,185,18,.5)",
    "--knob": "radial-gradient(circle at 45% 28%,#fff3b0 0%,#fdb912 45%,#b98200 100%)",
    "--knob-on": "radial-gradient(circle at 45% 28%,#ffffff 0%,#ffe27a 50%,#ffc21a 100%)",
    "--knob-deco": "var(--pk-gs,none) center/64% no-repeat",
    "--knob-bd": "#5c0b1d",
    "--fy": "#ffd35a", "--fbb": "#ffd35a", "--fa": "#ffd35a", "--fx": "#ffd35a",
    "--sym-fx": "drop-shadow(0 0 2px rgba(255,210,60,.7))",
    "--muted": "rgba(255,226,170,.85)", "--menu-bg": "rgba(30,4,10,.72)",
}, """
[data-th=gs] .shoulder,[data-th=gs] .ctl.on,[data-th=gs] .fb.on{color:#5c0b1d}
[data-th=gs] .tp-brand{letter-spacing:.44em;font-weight:700;text-shadow:0 1px 3px rgba(0,0,0,.7)}
[data-th=gs] #deco .d1{animation:tp-pulse 3.2s ease-in-out infinite}
[data-th=gs] #deco .em{width:min(36vh,36vw);height:min(36vh,36vw);margin:calc(min(36vh,36vw)/-2) 0 0 calc(min(36vh,36vw)/-2);filter:drop-shadow(0 0 22px rgba(253,185,18,.35))}
[data-th=gs] #deco .a1{display:block;background:""" + dots('#ffd35a', 40, .8, 2.2, 13) + """ 0 0/420px 420px;animation-duration:12s}
[data-th=gs] #deco .a3{display:block;border:2px solid rgba(253,185,18,.35);box-shadow:0 0 30px rgba(253,185,18,.25)}
[data-th=gs] #deco .a4{display:block;left:6%;bottom:0;width:30%;height:130%;transform-origin:50% 100%;background:""" + beam('rgba(255,215,120,.09)') + """;animation:tp-beamL 9s ease-in-out infinite}
[data-th=gs] .stick.live .ring{box-shadow:0 0 calc(var(--k)*8) rgba(255,200,40,.6),inset 0 0 calc(var(--k)*6) rgba(0,0,0,.5)}
""")

# ---------------- Mercedes-Benz: piyano siyahı, krom, ambiyans aydınlatma, elmas ızgara, gerçek yıldız
def merc_star(c="#d9dde3"):
    return (f"<circle cx='50' cy='50' r='46' fill='none' stroke='{c}' stroke-width='5'/>"
            f"<path d='M50 6L56 46L88 72L50 56L12 72L44 46Z' fill='{c}'/>")


T("mercedes", {
    "--bg": "radial-gradient(120% 90% at 50% -25%,#22262e 0%,transparent 58%),radial-gradient(70% 60% at 50% 115%,#14161b 0%,transparent 70%),linear-gradient(180deg,#0c0d10,#050506)",
    "--deco1": "radial-gradient(circle,rgba(225,230,240,.30) 0 1.1px,transparent 1.5px) 0 0/16px 16px,radial-gradient(circle,rgba(225,230,240,.22) 0 1.1px,transparent 1.5px) 8px 8px/16px 16px",
    "--deco2": "linear-gradient(180deg,rgba(255,255,255,.05),transparent 22%),linear-gradient(0deg,rgba(255,255,255,.04),transparent 18%)",
    "--deco3": f"{grain(.035)},radial-gradient(ellipse at center,transparent 50%,rgba(0,0,0,.65))",
    "--emblem": f"var(--pk-mercedes,{E(merc_star())})", "--em-op": ".14",
    "--acc": "#a9c4dc", "--acc2": "#59697a",
    "--disp": "'Avenir Next','SF Pro Display','Segoe UI',sans-serif",
    "--c-bg": "linear-gradient(180deg,rgba(255,255,255,.13),rgba(255,255,255,0) 46%),linear-gradient(180deg,#181a1f,#08090b)",
    "--c-bd": "rgba(215,222,232,.55)", "--c-fg": "#eef1f5",
    "--c-sh": "inset 0 1px 0 rgba(255,255,255,.35),inset 0 0 0 1px rgba(0,0,0,.55),0 0 0 1px rgba(255,255,255,.05),0 14px 30px rgba(0,0,0,.75)",
    "--c-on": "linear-gradient(180deg,rgba(140,220,255,.20),rgba(255,255,255,0) 60%),linear-gradient(180deg,#16232b,#090f13)", "--c-on-bd": "#a8ecff", "--glow": "rgba(120,215,255,.6)",
    "--sh-bg": f"{brushed(.18)},linear-gradient(180deg,#f2f4f7 0%,#c4c9d1 44%,#8f949d 56%,#cdd2d9 100%)",
    "--tp-bg": "linear-gradient(160deg,rgba(255,255,255,.12),rgba(255,255,255,0) 40%),linear-gradient(180deg,#121418,#050607)", "--tp-fg": "#dfe4ea",
    "--dp-bg": "linear-gradient(180deg,rgba(255,255,255,.12),rgba(255,255,255,0) 46%),linear-gradient(180deg,#181a1f,#08090b)", "--arrow": "#dfe4ea",
    "--fb-bg": "radial-gradient(120% 70% at 50% 0%,rgba(255,255,255,.18),rgba(255,255,255,0) 55%),radial-gradient(circle at 50% 60%,#14161a,#050506)",
    "--ring": "radial-gradient(circle,#060708 0 64%,rgba(220,226,235,.55) 65.5%,#0b0c0e 67.5%,#0b0c0e 100%)", "--ring-bd": "rgba(215,222,232,.35)",
    "--knob": "radial-gradient(circle at 40% 28%,#ffffff 0%,#d3d7de 34%,#8b9099 72%,#5c616a 100%)",
    "--knob-on": "radial-gradient(circle at 40% 28%,#ffffff 0%,#e2f6ff 36%,#9fbfd2 72%,#5d7484 100%)",
    "--knob-deco": f"var(--pk-mercedes,{E(merc_star('#3a3f47'))}) center/56% no-repeat",
    "--knob-bd": "rgba(255,255,255,.75)",
    "--fy": "#f2f4f7", "--fbb": "#f2f4f7", "--fa": "#f2f4f7", "--fx": "#f2f4f7",
    "--sym-fx": "drop-shadow(0 0 2px rgba(255,255,255,.55))",
    "--muted": "rgba(200,208,220,.72)", "--menu-bg": "rgba(4,5,6,.78)",
}, f"""
[data-th=mercedes] .shoulder{{color:#15171b;text-shadow:0 1px 0 rgba(255,255,255,.6);letter-spacing:.24em}}
[data-th=mercedes] .shoulder.on{{color:#06262f}}
[data-th=mercedes] .fb{{border-color:rgba(215,222,232,.6)}}
[data-th=mercedes] #deco .d1{{-webkit-mask:radial-gradient(70% 60% at 50% 100%,#000 10%,transparent 70%);mask:radial-gradient(70% 60% at 50% 100%,#000 10%,transparent 70%)}}
[data-th=mercedes] #deco .a1{{display:block;inset:0;background:linear-gradient(90deg,transparent 4%,rgba(110,215,255,.95) 30%,rgba(110,215,255,.95) 70%,transparent 96%) 0 0/100% 2px no-repeat,linear-gradient(90deg,transparent 4%,rgba(110,215,255,.95) 30%,rgba(110,215,255,.95) 70%,transparent 96%) 0 100%/100% 2px no-repeat,radial-gradient(60% 12% at 50% 0%,rgba(110,215,255,.28),transparent 100%),radial-gradient(60% 12% at 50% 100%,rgba(110,215,255,.28),transparent 100%);animation:amb1 12s ease-in-out infinite}}
[data-th=mercedes] #deco .a2{{display:block;inset:0;background:linear-gradient(90deg,transparent 4%,rgba(185,120,255,.95) 30%,rgba(255,170,90,.95) 70%,transparent 96%) 0 0/100% 2px no-repeat,linear-gradient(90deg,transparent 4%,rgba(185,120,255,.95) 30%,rgba(255,170,90,.95) 70%,transparent 96%) 0 100%/100% 2px no-repeat,radial-gradient(60% 12% at 50% 0%,rgba(185,120,255,.26),transparent 100%),radial-gradient(60% 12% at 50% 100%,rgba(255,170,90,.24),transparent 100%);opacity:0;animation:amb2 12s ease-in-out infinite}}
@keyframes amb1{{0%,100%{{opacity:1}}45%,55%{{opacity:0}}}}
@keyframes amb2{{0%,100%{{opacity:0}}45%,55%{{opacity:1}}}}
[data-th=mercedes] #deco .a3{{display:block;inset:0;background:linear-gradient(105deg,transparent 0 42%,rgba(255,255,255,.07) 48%,rgba(255,255,255,.16) 50%,rgba(255,255,255,.07) 52%,transparent 58% 100%);animation:tp-sweep 6s ease-in-out infinite}}
[data-th=mercedes] #deco .em{{filter:drop-shadow(0 0 18px rgba(255,255,255,.15))}}
[data-th=mercedes] .stick.live .ring{{box-shadow:0 0 calc(var(--k)*7) rgba(120,215,255,.55),inset 0 0 calc(var(--k)*6) rgba(0,0,0,.6)}}
[data-th=mercedes] .knob{{box-shadow:0 calc(var(--k)*2) calc(var(--k)*5) rgba(0,0,0,.7),inset 0 1px 0 #fff,inset 0 -2px 4px rgba(0,0,0,.35)}}
[data-th=mercedes] .tp-brand{{letter-spacing:.5em;font-weight:500;color:#e8ecf1}}
[data-th=mercedes] .ctl.on{{color:#bdefff}}
""")

# ---------------- BMW M: karbon, M renkleri, angel eyes, böbrek ızgara, gerçek logo
M_STRIPE = "linear-gradient(90deg,#3fa9f5 0 33.3%,#1c2a6e 33.3% 66.6%,#e22718 66.6%)"


def bmw_round():
    return ("<circle cx='50' cy='50' r='47' fill='#111'/><circle cx='50' cy='50' r='30' fill='#fff'/>"
            "<path d='M50 20A30 30 0 0 1 80 50H50ZM50 80A30 30 0 0 1 20 50H50Z' fill='#1c69d4'/>"
            "<circle cx='50' cy='50' r='47' fill='none' stroke='#9aa' stroke-width='2'/>")


T("bmw", {
    "--bg": "radial-gradient(70% 60% at 18% -10%,rgba(63,140,245,.22),transparent 60%),radial-gradient(55% 55% at 95% 110%,rgba(200,30,30,.14),transparent 62%),linear-gradient(165deg,#12151c 0%,#090a0e 60%,#050608 100%)",
    "--deco1": f"{carbon(.5, '#0d0e12', '#13141a', '#101116', '#121318', '#0e0f13', '#16171c')}",
    "--deco2": "linear-gradient(180deg,transparent 0 calc(100% - 22px),#3fa9f5 calc(100% - 22px) calc(100% - 19px),#1c2a6e calc(100% - 19px) calc(100% - 16px),#e22718 calc(100% - 16px) calc(100% - 13px),transparent calc(100% - 13px))",
    "--deco3": f"{grain(.035)},radial-gradient(ellipse at center,transparent 48%,rgba(0,0,0,.65))",
    "--emblem": U(f30_grille()), "--em-op": ".26",
    "--acc": "#3fa9f5", "--acc2": "#1c2a6e",
    "--disp": "'Avenir Next','SF Pro Display','Segoe UI',sans-serif",
    "--c-bg": "linear-gradient(180deg,rgba(255,255,255,.10),rgba(255,255,255,0) 45%),linear-gradient(180deg,#1b1e25,#0b0c10)",
    "--c-bd": "rgba(150,190,240,.28)", "--c-fg": "#eef4fb",
    "--c-sh": "inset 0 1px 0 rgba(255,255,255,.2),inset 0 -2px 4px rgba(0,0,0,.6),0 0 0 1px rgba(0,0,0,.6),0 12px 28px rgba(0,0,0,.65)",
    "--c-on": "linear-gradient(180deg,rgba(63,169,245,.35),rgba(63,169,245,.06) 70%),linear-gradient(180deg,#1b2330,#0b0d12)", "--c-on-bd": "#8fd0ff", "--glow": "rgba(80,175,255,.65)",
    "--sh-bg": f"{M_STRIPE} 0 0/100% 3px no-repeat,linear-gradient(180deg,rgba(255,255,255,.12),rgba(255,255,255,0) 50%),linear-gradient(180deg,#1d2028,#0c0d11)",
    "--sh-on": f"{M_STRIPE} 0 0/100% 4px no-repeat,linear-gradient(180deg,rgba(63,169,245,.4),rgba(63,169,245,.05) 70%),linear-gradient(180deg,#1d2633,#0c0e13)",
    "--tp-bg": f"{M_STRIPE} 50% 100%/60% 2px no-repeat,linear-gradient(170deg,rgba(255,255,255,.09),rgba(255,255,255,0) 38%),linear-gradient(180deg,#14161c,#07080b)", "--tp-fg": "#eef4fb",
    "--dp-bg": "linear-gradient(180deg,rgba(255,255,255,.10),rgba(255,255,255,0) 45%),linear-gradient(180deg,#1b1e25,#0b0c10)", "--arrow": "#cfe6ff",
    "--fb-bg": "radial-gradient(120% 70% at 50% 0%,rgba(255,255,255,.14),rgba(255,255,255,0) 55%),radial-gradient(circle at 50% 60%,#181b22,#07080b)",
    "--ring": "radial-gradient(circle,#07080a 0 63%,rgba(215,235,255,.9) 65%,rgba(90,180,255,.35) 67.5%,#0b0c0f 70%)", "--ring-bd": "rgba(140,200,255,.3)",
    "--knob": "radial-gradient(circle at 40% 28%,#f3f5f8 0%,#c3c9d2 40%,#737a85 80%,#4b5159 100%)",
    "--knob-on": "radial-gradient(circle at 40% 28%,#ffffff 0%,#dcefff 40%,#76acd9 80%,#3d5a78 100%)",
    "--knob-deco": f"var(--pk-bmw,{E(bmw_round())}) center/58% no-repeat",
    "--knob-bd": "rgba(255,255,255,.6)",
    "--fy": "#f2f6fb", "--fbb": "#f2f6fb", "--fa": "#f2f6fb", "--fx": "#f2f6fb",
    "--sym-fx": "drop-shadow(0 0 2px rgba(140,200,255,.7))",
    "--muted": "rgba(190,205,225,.72)", "--menu-bg": "rgba(6,7,10,.78)",
}, f"""
[data-th=bmw] .shoulder{{color:#fff;letter-spacing:.26em;text-shadow:0 1px 2px rgba(0,0,0,.6)}}
[data-th=bmw] #deco .d1{{opacity:.55;-webkit-mask:radial-gradient(70% 70% at 50% 45%,#000 20%,transparent 80%);mask:radial-gradient(70% 70% at 50% 45%,#000 20%,transparent 80%)}}
[data-th=bmw] #deco .d2{{filter:drop-shadow(0 0 6px rgba(63,169,245,.5))}}
[data-th=bmw] .ring{{animation:angel 3.2s ease-in-out infinite}}
@keyframes angel{{0%,100%{{box-shadow:0 0 calc(var(--k)*3) rgba(160,215,255,.4),inset 0 0 calc(var(--k)*6) rgba(0,0,0,.6)}}50%{{box-shadow:0 0 calc(var(--k)*8) rgba(160,215,255,.85),inset 0 0 calc(var(--k)*6) rgba(0,0,0,.6)}}}}
[data-th=bmw] #deco .a1{{display:block;inset:0;background:linear-gradient(100deg,transparent 0 40%,rgba(200,230,255,.07) 46%,rgba(230,245,255,.2) 50%,rgba(200,230,255,.07) 54%,transparent 60% 100%);animation:tp-sweep 5s ease-in-out infinite}}
[data-th=bmw] #deco .a2{{display:block;left:0;top:auto;bottom:14px;height:9px;width:22%;background:linear-gradient(90deg,transparent,rgba(255,255,255,.85) 50%,transparent);opacity:.7;animation:bmw-run 3.6s cubic-bezier(.5,0,.5,1) infinite}}
@keyframes bmw-run{{from{{transform:translate3d(-30vw,0,0)}}to{{transform:translate3d(130vw,0,0)}}}}
[data-th=bmw] #deco .em{{top:50%;width:min(36vw,68vh);height:min(12vw,22.7vh);margin:calc(min(12vw,22.7vh)/-2) 0 0 calc(min(36vw,68vh)/-2);animation:bmw-em 5s ease-in-out infinite;filter:drop-shadow(0 0 22px rgba(120,180,255,.18))}}
@keyframes bmw-em{{0%,100%{{opacity:var(--em-op)}}50%{{opacity:calc(var(--em-op) + .06)}}}}
body.has-logo[data-th=bmw] #deco .em{{background-image:var(--custom-logo);width:min(46vh,46vw);height:min(46vh,46vw);margin:calc(min(46vh,46vw)/-2) 0 0 calc(min(46vh,46vw)/-2)}}
[data-th=bmw] .tp-brand{{letter-spacing:.5em;font-weight:600}}
[data-th=bmw] .ctl.on{{color:#cfeaff}}
""")



# ================================================================== v6.3 YENİ TEMALAR
GLASS_SH = "inset 0 1px 0 rgba(255,255,255,.28),inset 0 -2px 6px rgba(0,0,0,.35),0 12px 26px rgba(0,0,0,.45)"

# ---------------- Kuzey Işıkları: yıldızlı gece, dalgalanan aurora perdeleri, karlı dağlar
T("aurora", {
    "--bg": "radial-gradient(80% 60% at 50% 30%,rgba(40,120,140,.25),transparent 70%),linear-gradient(180deg,#020617 0%,#061a2c 45%,#0a2b3b 72%,#04101c 100%)",
    "--deco1": f"{U(stars(170, 3))} center/cover no-repeat",
    "--deco2": f"{U(mountains_snow())} center bottom/cover no-repeat",
    "--deco3": f"{grain(.035)},radial-gradient(ellipse at center,transparent 55%,rgba(0,4,12,.6))",
    "--emblem": "none", "--em-op": "0",
    "--acc": "#3dffb0", "--acc2": "#a855f7",
    "--disp": "'Avenir Next','SF Pro Display','Segoe UI',sans-serif",
    "--c-bg": "linear-gradient(180deg,rgba(255,255,255,.14),rgba(255,255,255,.02) 50%),rgba(6,22,36,.62)",
    "--c-bd": "rgba(140,255,215,.28)", "--c-fg": "#eafffa", "--c-sh": GLASS_SH,
    "--c-on": "linear-gradient(160deg,rgba(61,255,176,.55),rgba(34,211,238,.35) 55%,rgba(168,85,247,.45)),rgba(6,22,36,.8)", "--c-on-bd": "#b8ffe6", "--glow": "rgba(61,255,176,.6)",
    "--sh-bg": "linear-gradient(90deg,#3dffb0,#22d3ee 50%,#a855f7) 0 0/100% 2px no-repeat,linear-gradient(180deg,rgba(255,255,255,.14),rgba(255,255,255,.02) 50%),rgba(6,22,36,.66)",
    "--tp-bg": "radial-gradient(90% 120% at 50% 130%,rgba(61,255,176,.30),transparent 65%),linear-gradient(180deg,rgba(255,255,255,.12),rgba(255,255,255,.02) 50%),rgba(6,22,36,.7)", "--tp-fg": "#eafffa",
    "--dp-bg": "linear-gradient(180deg,rgba(255,255,255,.14),rgba(255,255,255,.02) 50%),rgba(6,22,36,.62)", "--arrow": "#9ffff0",
    "--fb-bg": "radial-gradient(120% 70% at 50% 0%,rgba(255,255,255,.22),rgba(255,255,255,0) 55%),rgba(6,22,36,.66)",
    "--ring": "radial-gradient(circle,rgba(4,14,24,.85) 0 62%,transparent 63%),conic-gradient(from 0deg,#3dffb0,#22d3ee,#a855f7,#3dffb0)", "--ring-bd": "rgba(140,255,215,.3)",
    "--knob": "radial-gradient(circle at 40% 28%,#ffffff 0%,#c9fbff 30%,#5bb8c9 70%,#1e4c5c 100%)",
    "--knob-on": "radial-gradient(circle at 40% 28%,#ffffff 0%,#b9ffe3 30%,#3dd69b 70%,#145c43 100%)",
    "--knob-deco": "none", "--knob-bd": "rgba(200,255,240,.6)",
    "--fy": "#7dffcf", "--fbb": "#f9a8d4", "--fa": "#67e8f9", "--fx": "#c4b5fd",
    "--sym-fx": "drop-shadow(0 0 3px currentColor)",
    "--muted": "rgba(190,240,235,.75)", "--menu-bg": "rgba(2,10,20,.72)",
}, f"""
[data-th=aurora] #deco .a1{{display:block;left:-12%;right:-12%;top:-6%;height:80%;background:{U(aurora_curtain(1))} center/100% 100% no-repeat;mix-blend-mode:screen;transform-origin:50% 0;animation:au1 14s ease-in-out infinite alternate}}
[data-th=aurora] #deco .a2{{display:block;left:-18%;right:-18%;top:-12%;height:78%;background:{U(aurora_curtain(7, ('#7cff6b', '#2dd4bf', '#f472b6'), 160, 50))} center/100% 100% no-repeat;mix-blend-mode:screen;opacity:.75;transform-origin:50% 0;animation:au2 19s ease-in-out infinite alternate}}
@keyframes au1{{0%{{transform:translate3d(-4%,0,0) scaleY(1);opacity:.75}}50%{{transform:translate3d(2%,1%,0) scaleY(1.12);opacity:1}}100%{{transform:translate3d(5%,-1%,0) scaleY(.95);opacity:.8}}}}
@keyframes au2{{0%{{transform:translate3d(5%,0,0) scaleY(.9);opacity:.45}}50%{{transform:translate3d(-2%,2%,0) scaleY(1.15);opacity:.85}}100%{{transform:translate3d(-6%,0,0) scaleY(1);opacity:.55}}}}
[data-th=aurora] #deco .a3{{display:block;left:0;top:8%;width:28vh;height:2px;background:linear-gradient(90deg,transparent,#fff);border-radius:2px;opacity:0;animation:au-star 9s ease-in 3s infinite}}
@keyframes au-star{{0%{{transform:translate3d(70vw,0,0) rotate(-18deg);opacity:0}}2%{{opacity:1}}9%{{transform:translate3d(30vw,14vh,0) rotate(-18deg);opacity:0}}100%{{opacity:0}}}}
[data-th=aurora] #deco .a4{{display:block;inset:auto 0 18% 0;height:40%;background:radial-gradient(60% 60% at 50% 100%,rgba(61,255,176,.20),transparent 70%);animation:tp-pulse 6s ease-in-out infinite}}
[data-th=aurora] .tp-brand{{background:linear-gradient(90deg,#7dffcf,#67e8f9 40%,#c4b5fd 70%,#7dffcf);background-size:200% 100%;-webkit-background-clip:text;background-clip:text;color:transparent;animation:tp-shine 7s linear infinite;letter-spacing:.42em}}
[data-th=aurora] .stick.live .ring{{box-shadow:0 0 calc(var(--k)*8) rgba(61,255,176,.6),inset 0 0 calc(var(--k)*6) rgba(0,0,0,.5)}}
""")

# ---------------- Okyanus Derinliği: ışık hüzmeleri, kostik ışık, kabarcıklar, balık sürüsü, yosunlu taban
T("ocean", {
    "--bg": "radial-gradient(70% 50% at 50% -10%,rgba(140,240,255,.35),transparent 70%),linear-gradient(180deg,#0b7aa0 0%,#06507a 28%,#032c4c 62%,#010f20 100%)",
    "--deco1": f"{U(light_rays())} center top/cover no-repeat",
    "--deco2": f"{U(caustics())} 0 0/520px 520px",
    "--deco3": f"{U(seabed())} center bottom/cover no-repeat,radial-gradient(ellipse at center,transparent 55%,rgba(0,8,20,.6))",
    "--emblem": "none", "--em-op": "0",
    "--acc": "#5ee7ff", "--acc2": "#2f7bff",
    "--disp": "'Avenir Next','SF Pro Display','Segoe UI',sans-serif",
    "--c-bg": "linear-gradient(180deg,rgba(220,250,255,.24),rgba(220,250,255,.04) 55%),rgba(2,40,66,.5)",
    "--c-bd": "rgba(170,240,255,.38)", "--c-fg": "#e9fdff", "--c-sh": GLASS_SH,
    "--c-on": "linear-gradient(180deg,rgba(140,240,255,.55),rgba(47,123,255,.35)),rgba(2,40,66,.8)", "--c-on-bd": "#d8fbff", "--glow": "rgba(120,230,255,.65)",
    "--sh-bg": "linear-gradient(180deg,rgba(220,250,255,.26),rgba(220,250,255,.05) 55%),rgba(2,40,66,.55)",
    "--tp-bg": f"{U(bubbles(9, 14, 200))} 0 0/200px 200px,linear-gradient(180deg,rgba(220,250,255,.2),rgba(220,250,255,.03) 55%),rgba(2,40,66,.6)", "--tp-fg": "#e9fdff",
    "--dp-bg": "linear-gradient(180deg,rgba(220,250,255,.24),rgba(220,250,255,.04) 55%),rgba(2,40,66,.5)", "--arrow": "#bff6ff",
    "--fb-bg": "radial-gradient(circle at 36% 28%,rgba(255,255,255,.75) 0 8%,rgba(200,245,255,.28) 30%,rgba(40,140,190,.35) 75%,rgba(220,250,255,.55) 100%)",
    "--ring": "radial-gradient(circle,rgba(1,20,36,.7) 0 63%,rgba(170,240,255,.55) 65%,rgba(1,20,36,.7) 68%)", "--ring-bd": "rgba(170,240,255,.35)",
    "--knob": "radial-gradient(circle at 38% 28%,#ffffff 0 10%,#e9fbff 28%,#9fd9ea 62%,#4b8aa5 100%)",
    "--knob-on": "radial-gradient(circle at 38% 28%,#ffffff 0 10%,#d6fbff 28%,#6fe0ff 62%,#2f7bff 100%)",
    "--knob-deco": "none", "--knob-bd": "rgba(230,252,255,.7)",
    "--fy": "#6ff0c8", "--fbb": "#ff9fb3", "--fa": "#bff3ff", "--fx": "#d6b8ff",
    "--sym-fx": "drop-shadow(0 1px 2px rgba(0,30,60,.6))",
    "--muted": "rgba(200,240,255,.78)", "--menu-bg": "rgba(1,18,34,.7)",
}, f"""
[data-th=ocean] #deco .d1{{transform-origin:50% 0;animation:oc-rays 9s ease-in-out infinite alternate;mix-blend-mode:screen}}
@keyframes oc-rays{{0%{{transform:rotate(-2deg) scaleX(1);opacity:.65}}50%{{opacity:1}}100%{{transform:rotate(2.5deg) scaleX(1.06);opacity:.75}}}}
[data-th=ocean] #deco .d2{{opacity:.10;mix-blend-mode:screen;-webkit-mask:linear-gradient(180deg,#000,transparent 70%);mask:linear-gradient(180deg,#000,transparent 70%);animation:oc-caus 16s ease-in-out infinite alternate}}
@keyframes oc-caus{{from{{transform:translate3d(-2%,0,0) scale(1.05)}}to{{transform:translate3d(2%,1%,0) scale(1.12)}}}}
[data-th=ocean] #deco .a1{{display:block;background:{U(bubbles(5, 22))} 0 0/420px 420px;animation-duration:11s}}
[data-th=ocean] #deco .a2{{display:block;background:{U(bubbles(17, 30))} 120px 0/300px 300px;animation-duration:20s;opacity:.7}}
[data-th=ocean] #deco .a3{{display:block;left:0;top:22%;width:36vh;height:12vh;background:{U(fish_school())} center/contain no-repeat;animation:oc-fish 24s linear infinite}}
@keyframes oc-fish{{from{{transform:translate3d(-40vh,0,0)}}50%{{transform:translate3d(50vw,4vh,0)}}to{{transform:translate3d(120vw,-2vh,0)}}}}
[data-th=ocean] #deco .a4{{display:block;background:{dots('#dff8ff', 30, .5, 1.1, 37, 420, .5)} 0 0/420px 420px;animation-duration:40s}}
[data-th=ocean] .tp-brand{{letter-spacing:.44em;color:#eafcff;text-shadow:0 0 12px rgba(120,230,255,.6)}}
[data-th=ocean] .fb{{color:#fff}}
[data-th=ocean] .stick.live .ring{{box-shadow:0 0 calc(var(--k)*8) rgba(120,230,255,.65),inset 0 0 calc(var(--k)*6) rgba(0,0,0,.4)}}
""")

# ---------------- Lav / Volkan: bazalt, parlayan çatlaklar, akan magma nehri, kıvılcımlar
T("lava", {
    "--bg": "radial-gradient(90% 55% at 50% 115%,rgba(255,80,0,.45),transparent 70%),linear-gradient(180deg,#0f0403 0%,#1b0705 55%,#2a0b05 100%)",
    "--deco1": f"{U(basalt())} 0 0/600px 600px",
    "--deco2": f"{U(volcano())} center bottom/cover no-repeat",
    "--deco3": f"{U(lava_cracks(8, n=13))} center/cover no-repeat",
    "--emblem": "none", "--em-op": "0",
    "--acc": "#ff6a00", "--acc2": "#ffb020",
    "--disp": "'Avenir Next','SF Pro Display','Segoe UI',sans-serif",
    "--c-bg": "linear-gradient(180deg,rgba(255,255,255,.09),rgba(255,255,255,0) 45%),radial-gradient(120% 100% at 50% 130%,rgba(255,90,0,.38),transparent 60%),linear-gradient(180deg,#221412,#0b0605)",
    "--c-bd": "rgba(255,120,40,.5)", "--c-fg": "#ffd9a8",
    "--c-sh": "inset 0 1px 0 rgba(255,200,150,.14),inset 0 -2px 5px rgba(0,0,0,.6),0 0 0 1px rgba(0,0,0,.5),0 12px 26px rgba(0,0,0,.6)",
    "--c-on": "radial-gradient(120% 100% at 50% 0%,#ffe08a,#ff8a00 45%,#a31a00)", "--c-on-bd": "#ffe0b0", "--glow": "rgba(255,110,20,.75)",
    "--sh-bg": "linear-gradient(180deg,transparent calc(100% - 3px),#ff6a00 calc(100% - 3px)),linear-gradient(180deg,rgba(255,255,255,.10),rgba(255,255,255,0) 50%),linear-gradient(180deg,#241512,#0c0605)",
    "--sh-on": "radial-gradient(120% 100% at 50% 0%,#ffd27a,#ff6a00 60%,#8a1300)",
    "--tp-bg": "radial-gradient(90% 120% at 50% 140%,rgba(255,100,0,.35),transparent 65%),linear-gradient(180deg,rgba(255,255,255,.08),rgba(255,255,255,0) 40%),linear-gradient(180deg,#1d0f0c,#090403)", "--tp-fg": "#ffd9a8",
    "--dp-bg": "linear-gradient(180deg,rgba(255,255,255,.09),rgba(255,255,255,0) 45%),linear-gradient(180deg,#221412,#0b0605)", "--arrow": "#ff9a3d",
    "--fb-bg": "radial-gradient(120% 70% at 50% 0%,rgba(255,255,255,.12),rgba(255,255,255,0) 55%),radial-gradient(circle at 50% 120%,rgba(255,90,0,.45),transparent 60%),radial-gradient(circle,#1d110f,#080403)",
    "--ring": "radial-gradient(circle,#0b0504 0 62%,rgba(255,110,20,.7) 64%,#0b0504 67%)", "--ring-bd": "rgba(255,110,20,.4)",
    "--knob": "radial-gradient(circle at 45% 35%,#fff1a8 0%,#ffb020 22%,#ff5a00 50%,#8a1300 78%,#2a0a05 100%)",
    "--knob-on": "radial-gradient(circle at 45% 35%,#ffffff 0%,#ffe08a 25%,#ff8a00 55%,#b02000 85%,#3a0d05 100%)",
    "--knob-deco": "none", "--knob-bd": "#2a0a05",
    "--fy": "#ffb347", "--fbb": "#ff6a3d", "--fa": "#ffd27a", "--fx": "#ff8a3d",
    "--sym-fx": "drop-shadow(0 0 3px rgba(255,120,30,.9))",
    "--muted": "rgba(255,200,160,.75)", "--menu-bg": "rgba(14,4,2,.78)",
}, f"""
[data-th=lava] #deco .d1{{opacity:.9}}
[data-th=lava] #deco .d3{{mix-blend-mode:screen;animation:lv-glow 4.5s ease-in-out infinite}}
@keyframes lv-glow{{0%,100%{{opacity:.35}}50%{{opacity:.7}}}}
[data-th=lava] #deco .a1{{display:block;background:{U(embers())} 0 0/420px 420px;animation-duration:8s}}
[data-th=lava] #deco .a2{{display:block;left:0;right:-1200px;top:auto;bottom:-2%;height:26%;background:{U(lava_river())} 0 100%/1200px 100% repeat-x;animation:lv-flow 26s linear infinite}}
@keyframes lv-flow{{from{{transform:translate3d(0,0,0)}}to{{transform:translate3d(-1200px,0,0)}}}}
[data-th=lava] #deco .a3{{display:block;inset:auto 0 0 0;height:45%;background:radial-gradient(70% 80% at 50% 110%,rgba(255,120,20,.45),transparent 70%);animation:tp-flicker 1.6s ease-in-out infinite}}
[data-th=lava] #deco .a4{{display:block;left:50%;top:26%;width:60vh;height:40vh;margin:-20vh 0 0 -30vh;background:radial-gradient(closest-side,rgba(255,110,20,.35),transparent);animation:tp-pulse 3s ease-in-out infinite}}
[data-th=lava] .tp-brand{{letter-spacing:.44em;font-weight:700;background:linear-gradient(180deg,#fff1a8,#ff8a00 60%,#d42a00);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 0 6px rgba(255,100,0,.6))}}
[data-th=lava] .stick.live .ring{{box-shadow:0 0 calc(var(--k)*9) rgba(255,110,20,.8),inset 0 0 calc(var(--k)*6) rgba(0,0,0,.5)}}
[data-th=lava] .knob{{box-shadow:0 0 calc(var(--k)*5) rgba(255,100,0,.6),0 calc(var(--k)*2) calc(var(--k)*5) rgba(0,0,0,.6)}}
""")

# ---------------- Japon Sakura: alacakaranlık, Fuji ve ay, çiçekli dallar, dönerek düşen yapraklar
T("sakura", {
    "--bg": "linear-gradient(180deg,#2b1d4a 0%,#6a4189 34%,#c97fb0 62%,#f6b7cd 82%,#ffd9e2 100%)",
    "--deco1": f"{U(fuji_moon())} center bottom/cover no-repeat",
    "--deco2": f"{U(sakura_branch())} left top/min(54vh,40vw) auto no-repeat,{U(sakura_branch(True))} right top/min(48vh,34vw) auto no-repeat",
    "--deco3": f"{grain(.03)}",
    "--emblem": "none", "--em-op": "0",
    "--acc": "#ff7fb0", "--acc2": "#8a5cc8",
    "--disp": "'Hiragino Sans','Avenir Next','Segoe UI',sans-serif",
    "--c-bg": "linear-gradient(180deg,rgba(255,255,255,.5),rgba(255,255,255,.14) 55%,rgba(255,255,255,.22)),rgba(255,220,235,.2)",
    "--c-bd": "rgba(255,255,255,.7)", "--c-fg": "#ffffff",
    "--c-sh": "inset 0 1px 0 rgba(255,255,255,.9),inset 0 -3px 8px rgba(120,40,90,.22),0 10px 24px rgba(60,20,60,.35)",
    "--c-on": "linear-gradient(180deg,#ffffff,#ffd6e6)", "--c-on-bd": "#fff", "--glow": "rgba(255,190,220,.9)",
    "--sh-bg": "linear-gradient(180deg,transparent calc(100% - 3px),#e9c46a calc(100% - 3px)),linear-gradient(180deg,rgba(255,255,255,.18),rgba(255,255,255,0) 50%),linear-gradient(180deg,#7a2450,#3e0f2a)",
    "--sh-on": "linear-gradient(180deg,#a8346c,#5c163e)",
    "--tp-bg": f"{U(sakura_flower_svg())} 92% 50%/auto 70% no-repeat,linear-gradient(180deg,rgba(255,255,255,.45),rgba(255,255,255,.12) 60%),rgba(255,200,225,.25)", "--tp-fg": "#ffffff",
    "--dp-bg": "linear-gradient(180deg,rgba(255,255,255,.5),rgba(255,255,255,.14) 55%),rgba(255,220,235,.2)", "--arrow": "#ffffff",
    "--fb-bg": "radial-gradient(circle at 38% 28%,#ffffff 0%,#fff4f8 35%,#ffd6e6 75%,#f5a8c8 100%)",
    "--ring": "radial-gradient(circle,rgba(255,255,255,.10) 0 60%,rgba(255,255,255,.55) 66%,rgba(255,255,255,.12) 70%)", "--ring-bd": "rgba(255,255,255,.7)",
    "--knob": "radial-gradient(circle at 38% 28%,#ffffff 0 14%,#fff2f7 40%,#ffcfe0 75%,#f29abd 100%)",
    "--knob-on": "radial-gradient(circle at 38% 28%,#ffffff 0 14%,#ffd6e6 45%,#ff7fb0 100%)",
    "--knob-deco": f"{U(sakura_flower_svg())} center/72% no-repeat", "--knob-bd": "#fff",
    "--fy": "#e0407a", "--fbb": "#a8346c", "--fa": "#6a5acd", "--fx": "#ff6fa5",
    "--muted": "rgba(255,240,248,.95)", "--menu-bg": "rgba(60,20,60,.4)",
}, f"""
[data-th=sakura] .ctl{{text-shadow:0 1px 3px rgba(100,30,80,.45)}}
[data-th=sakura] .ctl.on,[data-th=sakura] .fb{{text-shadow:none}}
[data-th=sakura] .ctl.on{{color:#a8346c}}
[data-th=sakura] .shoulder{{color:#ffe9f2;letter-spacing:.24em}}
[data-th=sakura] .shoulder.on{{color:#fff}}
[data-th=sakura] #deco .d2{{transform-origin:50% 0;animation:sk-sway 7s ease-in-out infinite alternate}}
@keyframes sk-sway{{from{{transform:rotate(-.5deg)}}to{{transform:rotate(.6deg) translate3d(0,.4%,0)}}}}
[data-th=sakura] #deco .a1{{display:block;background:{U(petals_fall(6, 14))} 0 0/420px 420px;animation-duration:16s}}
[data-th=sakura] #deco .a2{{display:block;background:{U(petals_fall(19, 8))} 140px 60px/560px 560px;animation-duration:11s;filter:blur(.6px)}}
[data-th=sakura] #deco .a4{{display:block;background:{dots('#fff7c2', 18, .6, 1.4, 41, 420, .8)} 0 0/420px 420px;animation:tp-pulse 4s ease-in-out infinite}}
[data-th=sakura] .tp-brand{{letter-spacing:.42em;font-weight:600;text-shadow:0 0 10px rgba(255,255,255,.6),0 1px 2px rgba(120,40,90,.5)}}
[data-th=sakura] .knob{{box-shadow:0 calc(var(--k)*2) calc(var(--k)*5) rgba(100,30,80,.35),inset 0 1px 0 #fff}}
""")

# ---------------- Cyberpunk Neon Şehir: sarı-cam göbeği-pembe neon, perspektif ızgara, tarama çizgisi, glitch
T("cyber", {
    "--bg": "radial-gradient(60% 50% at 50% 100%,rgba(255,42,109,.35),transparent 70%),radial-gradient(50% 40% at 82% 8%,rgba(0,240,255,.22),transparent 70%),linear-gradient(180deg,#0a0614,#130a26 55%,#1d0b26)",
    "--deco1": f"{U(neon_city())} center bottom/cover no-repeat",
    "--deco2": f"{U(neon_grid())} center bottom/100% 24% no-repeat",
    "--deco3": "repeating-linear-gradient(180deg,rgba(0,0,0,.22) 0 1px,transparent 1px 3px),radial-gradient(ellipse at center,transparent 55%,rgba(5,0,12,.7))",
    "--emblem": U(neon_emblem()), "--em-op": ".3",
    "--acc": "#fcee0a", "--acc2": "#00f0ff",
    "--disp": "'Rajdhani','Avenir Next Condensed','DIN Condensed','Segoe UI',sans-serif",
    "--c-bg": "linear-gradient(180deg,rgba(252,238,10,.10),rgba(252,238,10,0) 50%),linear-gradient(180deg,#171024,#0a0712)",
    "--c-bd": "rgba(252,238,10,.75)", "--c-fg": "#fcee0a",
    "--c-sh": "0 0 10px rgba(252,238,10,.18),inset 0 0 10px rgba(252,238,10,.08),0 12px 26px rgba(0,0,0,.6)",
    "--c-on": "linear-gradient(180deg,#fff27a,#fcee0a)", "--c-on-bd": "#fffbc2", "--glow": "rgba(252,238,10,.75)",
    "--sh-bg": "repeating-linear-gradient(135deg,#0a0712 0 5px,transparent 5px 10px) 0 100%/100% 5px no-repeat,linear-gradient(180deg,#fff27a,#fcee0a 60%,#cfc200)",
    "--sh-on": "linear-gradient(180deg,#9ffcff,#00f0ff)",
    "--tp-bg": "linear-gradient(90deg,rgba(0,240,255,.12) 1px,transparent 1px) 0 0/14px 14px,linear-gradient(0deg,rgba(0,240,255,.12) 1px,transparent 1px) 0 0/14px 14px,linear-gradient(180deg,#140d22,#07040c)", "--tp-fg": "#fcee0a",
    "--dp-bg": "linear-gradient(180deg,rgba(252,238,10,.10),rgba(252,238,10,0) 50%),linear-gradient(180deg,#171024,#0a0712)", "--arrow": "#00f0ff",
    "--fb-bg": "radial-gradient(circle at 50% 35%,#1d1430,#07040c)",
    "--ring": "radial-gradient(circle,#0a0712 0 62%,rgba(0,240,255,.8) 63.5%,#0a0712 65.5%),repeating-conic-gradient(rgba(0,240,255,.35) 0 4deg,transparent 4deg 15deg)", "--ring-bd": "rgba(0,240,255,.45)",
    "--knob": "radial-gradient(circle at 45% 30%,#3a2e55 0%,#171024 60%,#07040c 100%)",
    "--knob-on": "radial-gradient(circle at 45% 30%,#5a4a00 0%,#2a2400 60%,#0a0800 100%)",
    "--knob-deco": f"{U(neon_emblem())} center/70% no-repeat", "--knob-bd": "#00f0ff",
    "--fy": "#fcee0a", "--fbb": "#ff2a6d", "--fa": "#00f0ff", "--fx": "#b026ff",
    "--sym-fx": "drop-shadow(0 0 3px currentColor)",
    "--muted": "rgba(160,250,255,.75)", "--menu-bg": "rgba(8,4,16,.8)",
}, f"""
[data-th=cyber] .shoulder{{color:#0a0712;letter-spacing:.2em;font-weight:700;border-radius:2px;clip-path:polygon(0 0,calc(100% - 12px) 0,100% 12px,100% 100%,12px 100%,0 calc(100% - 12px))}}
[data-th=cyber] .ctl.on{{color:#0a0712}}
[data-th=cyber] .touchpad,[data-th=cyber] .small,[data-th=cyber] .arm{{border-radius:3px}}
[data-th=cyber] .fb{{border-width:1.5px}}
[data-th=cyber] #deco .d1{{animation:cy-flick 5s steps(1) infinite}}
@keyframes cy-flick{{0%,100%{{opacity:1}}31%{{opacity:.82}}32%{{opacity:1}}71%{{opacity:.9}}72%{{opacity:1}}}}
[data-th=cyber] #deco .d2{{animation:tp-pulse 3s ease-in-out infinite}}
[data-th=cyber] #deco .em{{animation:cy-em 4s steps(1) infinite;filter:drop-shadow(0 0 20px rgba(252,238,10,.4))}}
@keyframes cy-em{{0%,100%{{opacity:var(--em-op);transform:none}}40%{{opacity:.5;transform:translate3d(-6px,0,0) skewX(-6deg)}}41%{{opacity:var(--em-op);transform:none}}77%{{opacity:.08}}78%{{opacity:var(--em-op);transform:translate3d(4px,0,0)}}79%{{transform:none}}}}
[data-th=cyber] #deco .a1{{display:block;inset:0;background:{U(glitch_bars(2))} center/100% 100% no-repeat;opacity:0;animation:cy-glitch 3.6s steps(1) infinite}}
[data-th=cyber] #deco .a2{{display:block;inset:0;background:{U(glitch_bars(9))} center/100% 100% no-repeat;opacity:0;animation:cy-glitch 5.3s steps(1) 1.4s infinite}}
@keyframes cy-glitch{{0%,100%{{opacity:0}}12%{{opacity:.9;transform:translate3d(-14px,0,0)}}13%{{opacity:0}}14%{{opacity:.7;transform:translate3d(10px,2px,0)}}15%{{opacity:0}}}}
[data-th=cyber] #deco .a3{{display:block;top:-260px;bottom:-260px;left:-80px;right:-80px;background:repeating-linear-gradient(100deg,transparent 0 13px,rgba(0,240,255,.07) 13px 14px);animation:tp-rain .45s linear infinite}}
[data-th=cyber] #deco .a4{{display:block;inset:0;background:linear-gradient(180deg,transparent 0 48%,rgba(0,240,255,.10) 50%,transparent 52%);animation:cy-scan 6s linear infinite}}
@keyframes cy-scan{{from{{transform:translate3d(0,-60%,0)}}to{{transform:translate3d(0,60%,0)}}}}
[data-th=cyber] .tp-brand{{letter-spacing:.5em;font-weight:700;color:#fcee0a;text-shadow:2px 0 0 rgba(255,42,109,.85),-2px 0 0 rgba(0,240,255,.85);animation:cy-txt 3s steps(1) infinite}}
@keyframes cy-txt{{0%,100%{{text-shadow:2px 0 0 rgba(255,42,109,.85),-2px 0 0 rgba(0,240,255,.85)}}48%{{text-shadow:-3px 0 0 rgba(255,42,109,.9),3px 0 0 rgba(0,240,255,.9)}}50%{{text-shadow:2px 0 0 rgba(255,42,109,.85),-2px 0 0 rgba(0,240,255,.85)}}}}
[data-th=cyber] .stick.live .ring{{box-shadow:0 0 calc(var(--k)*8) rgba(0,240,255,.7),inset 0 0 calc(var(--k)*6) rgba(0,0,0,.5)}}
""")

# ---------------- Kış / Yılbaşı: yıldızlı gece, kar yağışı, renkli yılbaşı ışıkları, karlı çamlar, süs topu analoglar
T("winter", {
    "--bg": "radial-gradient(70% 50% at 50% 0%,rgba(130,175,255,.28),transparent 70%),radial-gradient(40% 30% at 85% 12%,rgba(255,240,200,.18),transparent 70%),linear-gradient(180deg,#061230 0%,#0c2250 50%,#1a3a70 100%)",
    "--deco1": f"{U(stars(90, 5))} center/cover no-repeat",
    "--deco2": f"{U(winter_ground())} center bottom/cover no-repeat",
    "--deco3": f"{U(string_lights())} center top/max(100%,800px) 70px repeat-x,{grain(.03)}",
    "--emblem": U(snowflake()), "--em-op": ".1",
    "--acc": "#ff4a5e", "--acc2": "#2ecc71",
    "--disp": "'Avenir Next','SF Pro Display','Segoe UI',sans-serif",
    "--c-bg": "linear-gradient(180deg,rgba(255,255,255,.34),rgba(255,255,255,.08) 55%),rgba(170,200,255,.14)",
    "--c-bd": "rgba(255,255,255,.55)", "--c-fg": "#ffffff", "--c-sh": GLASS_SH,
    "--c-on": "radial-gradient(120% 100% at 50% 0%,#ff7a88,#d62839 60%,#7a0a16)", "--c-on-bd": "#ffd6db", "--glow": "rgba(255,90,110,.7)",
    "--sh-bg": "linear-gradient(180deg,transparent calc(100% - 6px),#f2d27a calc(100% - 6px) calc(100% - 3px),transparent calc(100% - 3px)),linear-gradient(180deg,rgba(255,255,255,.22),rgba(255,255,255,0) 50%),linear-gradient(180deg,#d62839,#7e0f1e)",
    "--sh-on": "linear-gradient(180deg,#ff5a6a,#b01e2e)",
    "--tp-bg": f"{U(snowflake('rgba(255,255,255,.35)'))} 8% 50%/auto 60% no-repeat,{U(snowflake('rgba(255,255,255,.35)'))} 92% 50%/auto 60% no-repeat,linear-gradient(180deg,rgba(255,255,255,.3),rgba(255,255,255,.06) 55%),rgba(170,200,255,.16)", "--tp-fg": "#ffffff",
    "--dp-bg": "linear-gradient(180deg,rgba(255,255,255,.18),rgba(255,255,255,0) 50%),linear-gradient(180deg,#1f7a4d,#0e3d27)", "--arrow": "#f2d27a",
    "--fb-bg": "radial-gradient(circle at 36% 28%,#ffd0d6 0%,#ff4a5e 22%,#b3122a 70%,#5a0712 100%)",
    "--ring": "radial-gradient(circle,rgba(8,24,60,.55) 0 62%,rgba(255,255,255,.6) 64%,rgba(8,24,60,.55) 67%)", "--ring-bd": "rgba(255,255,255,.45)",
    "--knob": f"{U(ornament())} center/100% no-repeat", "--knob-on": f"{U(ornament('#ffe27a', '#9a6a00'))} center/100% no-repeat",
    "--knob-deco": "none", "--knob-bd": "rgba(255,255,255,.0)",
    "--fy": "#fff3c4", "--fbb": "#fff3c4", "--fa": "#fff3c4", "--fx": "#fff3c4",
    "--sym-fx": "drop-shadow(0 1px 2px rgba(80,0,10,.7))",
    "--muted": "rgba(220,232,255,.85)", "--menu-bg": "rgba(4,12,32,.7)",
}, f"""
[data-th=winter] .shoulder{{color:#fff;letter-spacing:.22em;text-shadow:0 1px 2px rgba(80,0,10,.6)}}
[data-th=winter] .fb{{border:1.5px solid rgba(242,210,122,.85)}}
[data-th=winter] .fb::before{{content:"";position:absolute;left:50%;top:-6%;width:22%;height:12%;margin-left:-11%;border-radius:2px;background:linear-gradient(90deg,#8a6a1e,#ffe9a8,#8a6a1e)}}
[data-th=winter] .knob{{border:0;box-shadow:0 0 calc(var(--k)*4) rgba(255,90,110,.35),0 calc(var(--k)*2) calc(var(--k)*5) rgba(0,0,30,.5)}}
[data-th=winter] .knob::before{{content:"";position:absolute;left:50%;top:-12%;width:26%;height:16%;margin-left:-13%;border-radius:2px 2px 1px 1px;background:linear-gradient(90deg,#8a6a1e,#ffe9a8,#8a6a1e);z-index:1}}
[data-th=winter] #deco .em{{animation:tp-spin 60s linear infinite;width:min(40vh,40vw);height:min(40vh,40vw);margin:calc(min(40vh,40vw)/-2) 0 0 calc(min(40vh,40vw)/-2)}}
[data-th=winter] #deco .a1{{display:block;background:{U(snow(1, 80, 420, 2.2))} 0 0/420px 420px;animation-duration:14s}}
[data-th=winter] #deco .a2{{display:block;background:{U(snow(7, 22, 420, 4.2, True))} 90px 0/520px 520px;animation-duration:8s}}
[data-th=winter] #deco .a3{{display:block;left:50%;top:-30%;width:120vh;height:80vh;margin-left:-60vh;background:radial-gradient(closest-side,rgba(180,210,255,.18),transparent);animation:tp-pulse 6s ease-in-out infinite}}
[data-th=winter] .tp-brand{{letter-spacing:.44em;font-weight:600;color:#fff;text-shadow:0 0 12px rgba(180,220,255,.85)}}
[data-th=winter] .stick.live .ring{{box-shadow:0 0 calc(var(--k)*8) rgba(255,255,255,.6),inset 0 0 calc(var(--k)*6) rgba(0,0,0,.4)}}
""")

# ---------------- GTA VI: Leonida / Vice City günbatımı, sallanan palmiyeler, gerçek logo
T("gta6", {
    "--bg": "#120726",
    "--deco1": f"{U(vice_sunset())} center bottom/cover no-repeat",
    "--deco2": "radial-gradient(60% 40% at 50% 70%,rgba(255,120,160,.18),transparent 70%)",
    "--deco3": f"{grain(.035)},radial-gradient(ellipse at center,transparent 55%,rgba(10,0,25,.55))",
    "--emblem": "var(--pk-gta6,none)", "--em-op": ".62",
    "--acc": "#ff4f8b", "--acc2": "#ff8a3d",
    "--disp": "'Avenir Next','SF Pro Display','Segoe UI',sans-serif",
    "--c-bg": "linear-gradient(180deg,rgba(255,255,255,.15),rgba(255,255,255,.02) 50%),rgba(32,10,52,.66)",
    "--c-bd": "rgba(255,140,190,.5)", "--c-fg": "#ffffff", "--c-sh": GLASS_SH,
    "--c-on": "linear-gradient(135deg,#ff4f8b,#ff8a3d 60%,#ffcf6b)", "--c-on-bd": "#ffe0ec", "--glow": "rgba(255,110,160,.75)",
    "--sh-bg": "linear-gradient(180deg,rgba(255,255,255,.3),rgba(255,255,255,0) 50%,rgba(0,0,0,.12)),linear-gradient(90deg,#7b2ff7,#d6336c 50%,#ff8a3d)",
    "--sh-on": "linear-gradient(180deg,rgba(255,255,255,.45),rgba(255,255,255,.08)),linear-gradient(90deg,#9b5bff,#ff4f8b 50%,#ffb347)",
    "--tp-bg": "linear-gradient(90deg,#7b2ff7,#ff4f8b 50%,#ff8a3d) 50% 100%/100% 3px no-repeat,linear-gradient(180deg,rgba(255,255,255,.14),rgba(255,255,255,.02) 50%),rgba(32,10,52,.72)", "--tp-fg": "#ffffff",
    "--dp-bg": "linear-gradient(180deg,rgba(255,255,255,.15),rgba(255,255,255,.02) 50%),rgba(32,10,52,.66)", "--arrow": "#ffb3cf",
    "--fb-bg": "radial-gradient(120% 70% at 50% 0%,rgba(255,255,255,.22),rgba(255,255,255,0) 55%),rgba(32,10,52,.7)",
    "--ring": "radial-gradient(circle,rgba(20,8,40,.75) 0 62%,transparent 63%),conic-gradient(from 200deg,#7b2ff7,#ff4f8b,#ff8a3d,#ffcf6b,#5ff2c4,#7b2ff7)", "--ring-bd": "rgba(255,140,190,.4)",
    "--knob": "radial-gradient(circle at 45% 30%,#4a2a6e 0%,#24104a 60%,#12062a 100%)",
    "--knob-on": "radial-gradient(circle at 45% 30%,#7a3a8e 0%,#3a1660 60%,#1a0836 100%)",
    "--knob-deco": f"{U(vi_mark())} center/70% no-repeat", "--knob-bd": "rgba(255,160,200,.7)",
    "--fy": "#5ff2c4", "--fbb": "#ff4f8b", "--fa": "#5fc8ff", "--fx": "#ffb347",
    "--sym-fx": "drop-shadow(0 0 3px currentColor)",
    "--muted": "rgba(255,210,230,.8)", "--menu-bg": "rgba(18,6,36,.72)",
}, f"""
[data-th=gta6] .shoulder{{color:#fff;letter-spacing:.24em;font-weight:700;text-shadow:0 1px 3px rgba(60,0,40,.6)}}
[data-th=gta6] #deco .em{{top:52%;width:min(60vh,40vw);height:min(60vh,40vw);margin:calc(min(60vh,40vw)/-2) 0 0 calc(min(60vh,40vw)/-2);filter:drop-shadow(0 8px 24px rgba(40,0,60,.55));animation:g6-em 6s ease-in-out infinite}}
@keyframes g6-em{{0%,100%{{transform:scale(1)}}50%{{transform:scale(1.03)}}}}
[data-th=gta6] #deco .a1{{display:block;left:-3%;top:auto;bottom:0;width:min(68vh,40vw);height:100%;background:{U(palms())} left bottom/contain no-repeat;transform-origin:10% 100%;animation:g6-sway 6s ease-in-out infinite alternate}}
[data-th=gta6] #deco .a2{{display:block;left:auto;right:-3%;top:auto;bottom:0;width:min(60vh,36vw);height:92%;background:{U(palms(True))} right bottom/contain no-repeat;transform-origin:90% 100%;animation:g6-sway2 7s ease-in-out infinite alternate}}
@keyframes g6-sway{{from{{transform:rotate(-.8deg)}}to{{transform:rotate(1.4deg)}}}}
@keyframes g6-sway2{{from{{transform:rotate(1deg)}}to{{transform:rotate(-1.3deg)}}}}
[data-th=gta6] #deco .a3{{display:block;left:0;top:12%;width:24vh;height:8vh;background:{U(birds())} center/contain no-repeat;animation:g6-birds 30s linear infinite}}
@keyframes g6-birds{{from{{transform:translate3d(-30vh,0,0)}}to{{transform:translate3d(120vw,-4vh,0)}}}}
[data-th=gta6] #deco .a4{{display:block;left:50%;bottom:0;width:70vh;height:20%;margin-left:-35vh;background:repeating-linear-gradient(180deg,rgba(255,200,150,.35) 0 1px,transparent 1px 5px);-webkit-mask:radial-gradient(50% 100% at 50% 0%,#000,transparent);mask:radial-gradient(50% 100% at 50% 0%,#000,transparent);animation:tp-flicker 2.4s ease-in-out infinite}}
[data-th=gta6] .tp-brand{{letter-spacing:.44em;font-weight:800;background:linear-gradient(90deg,#ffcf6b,#ff8a3d 30%,#ff4f8b 60%,#9b5bff);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 1px 2px rgba(20,0,40,.6))}}
[data-th=gta6] .stick.live .ring{{box-shadow:0 0 calc(var(--k)*8) rgba(255,110,160,.7),inset 0 0 calc(var(--k)*6) rgba(0,0,0,.4)}}
""")


# ---------------- (tema sonu)
ROLE_CSS = {
    "rise": "top:-420px;bottom:-420px;left:0;right:0;animation:tp-rise 16s linear infinite",
    "fall": "top:-560px;bottom:-560px;left:0;right:0;animation:tp-fall 16s linear infinite",
    "sweep": "inset:0;background:" + SWEEP + ";animation:tp-sweep 7s ease-in-out infinite",
    "ripple": "left:50%;top:52%;width:80vh;height:80vh;margin:-40vh 0 0 -40vh;border-radius:50%;animation:tp-ripple 4s ease-out infinite",
}
ROLES = {
    "tactpad": {"a1": "rise", "a2": "sweep"}, "spider": {"a1": "ripple", "a2": "ripple", "a3": "rise", "a4": "sweep"},
    "hulk": {"a1": "rise"}, "thor": {"a4": "rise"}, "barbie": {"a1": "rise", "a2": "sweep"}, "bjk": {"a2": "rise"},
    "fb": {"a1": "rise", "a2": "sweep", "a3": "ripple"}, "gs": {"a1": "rise", "a2": "sweep", "a3": "ripple"},
    "ocean": {"a1": "rise", "a2": "rise", "a4": "fall"}, "lava": {"a1": "rise"}, "sakura": {"a1": "fall", "a2": "fall", "a3": "sweep"},
    "winter": {"a1": "fall", "a2": "fall", "a4": "sweep"}, "aurora": {},
}


SWEEP_LAYERS = {"mercedes": ("a3",), "bmw": ("a1",)}


PACK_KEYS = {"mercedes": ["mercedes"], "bmw": ["bmw"], "spider": [], "iron": ["ironhelm"],
             "hulk": ["hulkfist"], "thor": [], "batman": ["batman"], "barbie": ["barbie"],
             "bjk": ["bjk", "bjkeagle"], "fb": ["fb"], "gs": ["gs"], "gta6": ["gta6"]}
DARK_BTN = {"bjk": "#0b0b0d", "fb": "#0b1f4b", "batman": "#141414"}
DATA_URI = re.compile(r'url\("data:image/svg\+xml,([^"]*)"\)')


def theme_css(name, t):
    out = []
    decl = ";".join(f"{k}:{v}" for k, v in t["vars"].items())
    out.append(f"[data-th={name}]{{{decl}}}")
    for layer, role in ROLES.get(name, {}).items():
        out.append(f"[data-th={name}] #deco .{layer}{{{ROLE_CSS[role]}}}")
        if role == "sweep":
            out.append(f"body:not(.sweep-on)[data-th={name}] #deco .{layer}{{display:none!important}}")
    for layer in SWEEP_LAYERS.get(name, ()):
        out.append(f"body:not(.sweep-on)[data-th={name}] #deco .{layer}{{display:none!important}}")
    out.append(t["extra"].strip())
    if name in DARK_BTN:
        c = DARK_BTN[name]
        out.append(f"[data-th={name}] .btn-primary,[data-th={name}] .st-nav .back,[data-th={name}] .st-nav button.on,[data-th={name}] .seg button.on,[data-th={name}] .slot.full .sn i,[data-th={name}] #editbar .btn-primary{{color:{c}}}")
    return "\n".join(out) + "\n"


def main() -> None:
    """themes.css: ortak + yalnızca TactPad (gömülü).
    themes/<id>.css + themes/<id>/*.svg: indirilebilir temalar. Dokular CSS'e gömülmez, ayrı dosyadır
    (iPhone Safari'de dev data-URI değerleri temanın tamamen yok sayılmasına yol açıyordu)."""
    base = ["/* Otomatik üretildi: tools/build_themes.py — elle düzenlemeyin */", COMMON.strip(), theme_css("tactpad", THEMES["tactpad"]),
            "body.noanim #deco *,body.noanim .knob,body.noanim .knob i,body.noanim .tp-brand{animation:none!important}"]
    OUT.write_text("\n".join(base) + "\n", "utf-8")
    print(f"{OUT.name}: {OUT.stat().st_size/1024:.0f} KB")
    tdir = OUT.parent / "themes"
    if tdir.exists():
        shutil.rmtree(tdir)
    tdir.mkdir()
    index = {}
    for name, t in THEMES.items():
        if name == "tactpad":
            continue
        css = theme_css(name, t)
        files = {}

        def sub(m):
            raw = unquote(m.group(1))
            fn = hashlib.sha1(raw.encode()).hexdigest()[:10] + ".svg"
            if fn not in files:
                files[fn] = raw
            return f'url("@T/{fn}")'
        css = DATA_URI.sub(sub, css)
        (tdir / name).mkdir()
        for fn, raw in files.items():
            (tdir / name / fn).write_text(raw, "utf-8")
        (tdir / f"{name}.css").write_text(css, "utf-8")
        total = len(css.encode()) + sum(len(r.encode()) for r in files.values())
        ver = hashlib.sha1((css + "".join(sorted(files))).encode()).hexdigest()[:10]
        index[name] = {"css": f"{name}.css", "files": sorted(files), "bytes": total, "v": ver, "pack": PACK_KEYS.get(name, [])}
        print(f"  {name:9s} css {len(css)/1024:5.1f} KB  doku {len(files):2d} dosya  toplam {total/1024:6.1f} KB")
    (tdir / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1), "utf-8")


if __name__ == "__main__":
    main()
