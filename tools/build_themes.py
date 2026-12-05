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

def web_corner(color: str, w: float = 2.0, op: float = .55) -> str:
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
    return svg(f"<path d='{''.join(p)}' fill='none' stroke='{color}' stroke-width='{w}' stroke-opacity='{op}' stroke-linecap='round'/>",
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

def cracks() -> str:
    random.seed(11)
    paths = []
    for _ in range(9):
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
    body = (f"<path d='{d}' fill='none' stroke='#020402' stroke-opacity='.75' stroke-width='5' stroke-linejoin='round'/>"
            f"<path d='{d}' fill='none' stroke='#9dff4a' stroke-opacity='.45' stroke-width='1.3' stroke-linejoin='round'/>")
    return svg(body, "0 0 800 400", "preserveAspectRatio='xMidYMid slice'")


def gamma_dots() -> str:
    random.seed(5)
    b = "".join(f"<circle cx='{random.uniform(0,800):.0f}' cy='{random.uniform(0,400):.0f}' r='{random.uniform(.8,2.6):.1f}' fill='#b6ff5a' fill-opacity='{random.uniform(.2,.7):.2f}'/>" for _ in range(70))
    return svg(b, "0 0 800 400", "preserveAspectRatio='xMidYMid slice'")

# ------------------------------------------------------------------ Thor

def lightning() -> str:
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
            f"<path d='{d}' fill='none' stroke='#9fd4ff' stroke-width='9' filter='url(#g)' stroke-opacity='.9'/>"
            f"<path d='{d}' fill='none' stroke='#eef8ff' stroke-width='2.2' stroke-linejoin='round'/>")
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


def rune_band() -> str:
    b = ""
    for i in range(24):
        r = RUNES[i % len(RUNES)]
        b += f"<path transform='translate({20+i*33} 4)' d='{r}' fill='none' stroke='#9fd4ff' stroke-width='1.6' stroke-linecap='round' stroke-linejoin='round'/>"
    return svg(f"<g stroke-opacity='.28'>{b}</g>", "0 0 800 24", "preserveAspectRatio='xMidYMax meet'")


def rune_ring() -> str:
    b = ""
    for i in range(8):
        a = i * 45
        b += f"<g transform='rotate({a}) translate(-4 -48) scale(.5)'><path d='{RUNES[i]}' fill='none' stroke='#cfe8ff' stroke-width='2.4' stroke-linecap='round'/></g>"
    return svg(f"<g stroke-opacity='.8'>{b}</g>", "-50 -50 100 100")

# ------------------------------------------------------------------ Gotham

def skyline() -> str:
    random.seed(21)
    b = []
    for layer, (col, hmin, hmax, wop) in enumerate((("#161a28", 60, 150, .25), ("#0b0d14", 30, 115, .55))):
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
                    if random.random() < .12:
                        b.append(f"<rect x='{wx}' y='{wy}' width='3' height='4' fill='#ffd45a' fill-opacity='{wop*random.uniform(.4,1):.2f}'/>")
            x += w + random.randint(-4, 3)
    return svg("".join(b), "0 0 800 200", "preserveAspectRatio='xMidYMax slice'")


BAT = "M0 0c4-5 9-5 12-1 1-3 3-4 4-2 1-2 3-1 4 2 3-4 8-4 12 1-5-1-8 1-9 4-2-2-5-2-6 1-1-3-4-3-6-1-1-3-4-5-11-4z"


def bats() -> str:
    random.seed(9)
    b = "".join(f"<path transform='translate({random.uniform(110,330):.0f} {random.uniform(70,150):.0f}) scale({random.uniform(.35,.8):.2f})' d='{BAT}' fill='#05060a'/>" for _ in range(7))
    return svg(b, "0 0 800 400", "preserveAspectRatio='xMidYMid slice'")

# ------------------------------------------------------------------ Barbie


def sparkles() -> str:
    random.seed(4)
    star = "M0-10C1-2 2-1 10 0 2 1 1 2 0 10-1 2-2 1-10 0-2-1-1-2 0-10Z"
    b = "".join(f"<path transform='translate({random.uniform(0,800):.0f} {random.uniform(0,400):.0f}) scale({random.uniform(.25,1.1):.2f})' d='{star}' fill='#fff' fill-opacity='{random.uniform(.35,.95):.2f}'/>" for _ in range(46))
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

# ------------------------------------------------------------------ CSS

THEMES = {}

THEMES["tactpad"] = dict(vars={
    "--bg": "radial-gradient(120% 90% at 50% -10%,#1b2352 0%,transparent 60%),radial-gradient(80% 80% at 110% 110%,#2d1252 0%,transparent 60%),radial-gradient(70% 70% at -10% 110%,#073a4e 0%,transparent 55%),#05060d",
    "--deco1": "radial-gradient(42% 58% at 26% 36%,rgba(60,130,255,.42),transparent 70%),radial-gradient(38% 52% at 74% 62%,rgba(180,90,255,.40),transparent 70%),radial-gradient(34% 44% at 50% 108%,rgba(0,230,255,.30),transparent 70%),radial-gradient(22% 30% at 88% 8%,rgba(255,80,190,.22),transparent 70%)",
    "--deco2": "radial-gradient(rgba(255,255,255,.07) 1px,transparent 1.3px) 0 0/22px 22px",
    "--deco3": f"{tactpad_lines()} center/cover no-repeat",
    "--acc": "#5b8cff", "--acc2": "#a46bff",
    "--c-bg": f"linear-gradient(180deg,rgba(255,255,255,.13),rgba(255,255,255,.035))",
    "--c-bd": "rgba(150,180,255,.24)",
    "--c-sh": "inset 0 1px 0 rgba(255,255,255,.16),0 8px 24px rgba(0,0,0,.45)",
    "--c-on": "linear-gradient(180deg,rgba(91,140,255,.65),rgba(164,107,255,.5))", "--c-on-bd": "rgba(185,210,255,.95)", "--glow": "rgba(110,150,255,.8)",
    "--sh-bg": "linear-gradient(180deg,rgba(110,150,255,.26),rgba(255,255,255,.04))",
    "--tp-bg": "linear-gradient(135deg,rgba(63,215,255,.16),rgba(180,107,255,.16)),rgba(10,12,30,.5)", "--tp-fg": "#cfe0ff",
    "--ring": "radial-gradient(circle,rgba(91,140,255,.05) 40%,rgba(91,140,255,.14) 68%,rgba(91,140,255,.02) 71%)", "--ring-bd": "rgba(140,170,255,.28)",
    "--knob": "radial-gradient(circle at 35% 30%,#56619f,#1c1f3d 70%)", "--knob-on": "radial-gradient(circle at 35% 30%,#9cb8ff,#5040c0 75%)",
    "--knob-deco": "repeating-radial-gradient(circle,transparent 0 3px,rgba(255,255,255,.07) 3px 4px)",
    "--fy": "#3fe0c5", "--fbb": "#ff5c7a", "--fa": "#7aa2ff", "--fx": "#f493de",
    "--menu-bg": "rgba(8,10,25,.6)",
}, extra="""
[data-th=tactpad] #deco .d1{animation:tp-aurora 18s ease-in-out infinite alternate}
[data-th=tactpad] #deco .d2{-webkit-mask:radial-gradient(70% 70% at 50% 50%,#000,transparent);mask:radial-gradient(70% 70% at 50% 50%,#000,transparent)}
@keyframes tp-aurora{0%{transform:translate(0,0) scale(1)}50%{transform:translate(4%,-3%) scale(1.1)}100%{transform:translate(-4%,3%) scale(1.05)}}
[data-th=tactpad] .ctl{border-color:rgba(140,185,255,.32)}
[data-th=tactpad] .fb{box-shadow:inset 0 0 0 1.5px color-mix(in srgb,currentColor 55%,transparent),inset 0 0 calc(var(--k)*4) color-mix(in srgb,currentColor 30%,transparent),0 8px 22px rgba(0,0,0,.45)}
[data-th=tactpad] .shoulder{background:linear-gradient(180deg,rgba(91,140,255,.38),rgba(164,107,255,.18));border-color:rgba(160,190,255,.45)}
[data-th=tactpad] .knob{box-shadow:0 0 calc(var(--k)*4) rgba(110,150,255,.45),0 calc(var(--k)*2) calc(var(--k)*5) rgba(0,0,0,.6),inset 0 1px 0 rgba(255,255,255,.3)}
[data-th=tactpad] .ring{box-shadow:0 0 calc(var(--k)*5) rgba(91,140,255,.18),inset 0 0 calc(var(--k)*6) rgba(0,0,0,.5)}
[data-th=tactpad] .tp-brand{background:linear-gradient(90deg,#6fe0ff,#a98bff,#ff8bd8);-webkit-background-clip:text;background-clip:text;color:transparent;text-shadow:none}
""")

THEMES["spider"] = dict(vars={
    "--bg": "linear-gradient(118deg,#d0141f 0%,#a50f19 40%,#5a0a1e 50%,#122a78 58%,#0a1a4f 100%)",
    "--deco1": f"{web_corner('#120208', 2.2, .6)} left top/62% auto no-repeat,{web_corner('#aac4ff', 1.6, .28)} right bottom/58% auto no-repeat",
    "--deco2": "radial-gradient(rgba(0,0,0,.22) 1.1px,transparent 1.5px) 0 0/7px 7px",
    "--deco3": "radial-gradient(ellipse at center,transparent 45%,rgba(0,0,0,.55))",
    "--acc": "#e2222e", "--acc2": "#1d43b8",
    "--disp": "'Arial Black','Avenir Next Condensed',Impact,sans-serif",
    "--c-bg": f"{web_circle('#2a0207', .9, .45)} center/140% no-repeat,linear-gradient(180deg,#ec2733,#a3111b)",
    "--c-bd": "#14040a", "--c-fg": "#fff",
    "--c-sh": "inset 0 1px 0 rgba(255,255,255,.3),inset 0 -2px 3px rgba(0,0,0,.35),0 6px 16px rgba(0,0,0,.5)",
    "--c-on": "linear-gradient(180deg,#ff5a66,#d0141f)", "--c-on-bd": "#fff", "--glow": "rgba(255,255,255,.85)",
    "--sh-bg": f"{web_circle('#000', .8, .35)} center/120% no-repeat,linear-gradient(180deg,#2a50c9,#0f2a7a)",
    "--tp-bg": f"{web_corner('#000', 3, .35)} left top/50% auto no-repeat,linear-gradient(180deg,#1f45b8,#0c2266)", "--tp-fg": "#fff",
    "--dp-bg": "linear-gradient(180deg,#2a50c9,#0f2a7a)", "--arrow": "#fff",
    "--fb-bg": "radial-gradient(circle at 38% 30%,#ffffff,#dde3ef 60%,#b9c2d6)",
    "--ring": f"{web_circle('#9db5ff', 1, .5)} center/100% no-repeat,radial-gradient(circle,#0e1f5a,#081440)", "--ring-bd": "#000",
    "--knob": f"{web_circle('#1b0306', 1.1, .7)} center/112% no-repeat,radial-gradient(circle at 35% 30%,#ff4c58,#a10f19 70%)",
    "--knob-on": f"{web_circle('#fff', 1.1, .7)} center/112% no-repeat,radial-gradient(circle at 35% 30%,#ff7a84,#d0141f 70%)",
    "--knob-bd": "#000",
    "--fy": "#0f2a7a", "--fbb": "#d0141f", "--fa": "#0f2a7a", "--fx": "#d0141f",
    "--muted": "rgba(255,255,255,.8)", "--menu-bg": "rgba(5,10,35,.7)",
}, extra="""
[data-th=spider] .fb{border:2px solid #0b0b10}
[data-th=spider] .fb svg{filter:none}
[data-th=spider] .shoulder,[data-th=spider] .tp-brand{text-shadow:2px 2px 0 #000}
[data-th=spider] #deco .d2{-webkit-mask:linear-gradient(118deg,#000 30%,transparent 55%);mask:linear-gradient(118deg,#000 30%,transparent 55%)}
""")

THEMES["iron"] = dict(vars={
    "--bg": "radial-gradient(90% 80% at 50% 0%,#3d0b0b 0%,transparent 60%),radial-gradient(60% 60% at 50% 50%,rgba(40,140,170,.12),transparent 70%),linear-gradient(160deg,#1a0d0b 0%,#0b0a0d 50%,#170b06 100%)",
    "--deco1": f"{iron_hud()} center/cover no-repeat",
    "--deco2": f"{HEX} 0 0/28px 48.5px",
    "--deco3": "linear-gradient(180deg,transparent 0 46%,rgba(111,233,255,.10) 50%,transparent 54% 100%) 0 0/100% 300% no-repeat,repeating-linear-gradient(0deg,rgba(111,233,255,.035) 0 1px,transparent 1px 3px)",
    "--acc": "#e0362c", "--acc2": "#e3b04b",
    "--disp": "'Avenir Next','Eurostile','Segoe UI',sans-serif",
    "--c-bg": "linear-gradient(180deg,#d42a22 0%,#93160f 55%,#5c0b07 100%)",
    "--c-bd": "#e3b04b", "--c-fg": "#fff1dc",
    "--c-sh": "inset 0 1px 0 rgba(255,220,150,.5),inset 0 -3px 5px rgba(0,0,0,.45),0 6px 18px rgba(0,0,0,.65)",
    "--c-on": "linear-gradient(180deg,#ff4c3f,#b8170f)", "--c-on-bd": "#7df4ff", "--glow": "rgba(110,240,255,.85)",
    "--sh-bg": "linear-gradient(180deg,#f8d57a 0%,#d19a35 55%,#8c5e16 100%)",
    "--tp-bg": f"{HEX} 0 0/14px 24.25px,linear-gradient(180deg,rgba(18,40,52,.92),rgba(6,12,16,.95))", "--tp-fg": "#7df4ff",
    "--dp-bg": "linear-gradient(180deg,#2a1d1b,#140e0d)", "--arrow": "#7df4ff",
    "--fb-bg": "radial-gradient(circle at 40% 35%,#2c1612,#110706)",
    "--ring": "radial-gradient(circle,#140c0b 0 70%,transparent 70.5%),repeating-conic-gradient(rgba(125,244,255,.5) 0 2deg,transparent 2deg 15deg),#0d0909", "--ring-bd": "#e3b04b",
    "--knob": "radial-gradient(circle,#f2feff 0 10%,#8ff0ff 16%,#1fa4c9 28%,#0b3346 42%,#1b1b20 56%,#2b2b31 100%)",
    "--knob-on": "radial-gradient(circle,#fff 0 14%,#b4f7ff 22%,#3cc8ee 34%,#0d4a63 48%,#1b1b20 60%)",
    "--knob-deco": "repeating-conic-gradient(from 10deg,rgba(130,240,255,.7) 0 9deg,transparent 9deg 30deg)",
    "--knob-bd": "#e3b04b",
    "--fy": "#7df4ff", "--fbb": "#7df4ff", "--fa": "#7df4ff", "--fx": "#7df4ff",
    "--muted": "#e8c88a", "--menu-bg": "rgba(15,6,4,.75)",
}, extra="""
[data-th=iron] .shoulder{color:#3a1a05;text-shadow:0 1px 0 rgba(255,240,200,.6)}
[data-th=iron] .shoulder.on{color:#fff}
[data-th=iron] .fb{border-color:#e3b04b;border-width:2px}
[data-th=iron] .knob i{-webkit-mask:radial-gradient(circle,transparent 47%,#000 48% 64%,transparent 65%);mask:radial-gradient(circle,transparent 47%,#000 48% 64%,transparent 65%)}
[data-th=iron] .knob{animation:iron-pulse 2.6s ease-in-out infinite}
[data-th=iron] .tp-brand{font-family:'Avenir Next',sans-serif;letter-spacing:.3em}
@keyframes iron-pulse{0%,100%{box-shadow:0 0 calc(var(--k)*3) rgba(125,244,255,.45),0 calc(var(--k)*2) calc(var(--k)*5) rgba(0,0,0,.6)}50%{box-shadow:0 0 calc(var(--k)*7) rgba(125,244,255,.85),0 calc(var(--k)*2) calc(var(--k)*5) rgba(0,0,0,.6)}}
[data-th=iron] #deco .d3{animation:iron-scan 5s linear infinite}
@keyframes iron-scan{from{background-position:0 100%,0 0}to{background-position:0 -200%,0 0}}
[data-th=iron] #deco .d2{-webkit-mask:radial-gradient(60% 70% at 50% 50%,transparent 30%,#000 80%);mask:radial-gradient(60% 70% at 50% 50%,transparent 30%,#000 80%)}
""")

THEMES["hulk"] = dict(vars={
    "--bg": "radial-gradient(80% 70% at 50% 115%,#2f7412 0%,transparent 60%),radial-gradient(70% 60% at 0% 0%,#3d1a55 0%,transparent 60%),radial-gradient(60% 60% at 100% 10%,#24400f 0%,transparent 60%),linear-gradient(180deg,#101b0a,#070f08)",
    "--deco1": f"{cracks()} center/cover no-repeat",
    "--deco2": f"{gamma_dots()} center/cover no-repeat",
    "--deco3": "radial-gradient(ellipse at center,transparent 50%,rgba(30,6,45,.55))",
    "--acc": "#6fd12e", "--acc2": "#7b3fa8",
    "--disp": "'Arial Black','Avenir Next Condensed',Impact,sans-serif",
    "--c-bg": f"{NOISE} 0 0/120px,radial-gradient(circle at 30% 22%,rgba(255,255,255,.18),transparent 45%),linear-gradient(180deg,#63ad2c,#2f6b14 60%,#1b440a)",
    "--c-bd": "#2a0f3d", "--c-fg": "#efffe0",
    "--c-sh": "inset 0 1px 0 rgba(220,255,180,.35),inset 0 -3px 6px rgba(0,0,0,.4),0 6px 16px rgba(0,0,0,.6)",
    "--c-on": f"{NOISE} 0 0/120px,linear-gradient(180deg,#b6ff5a,#5fae22)", "--c-on-bd": "#e6ffbf", "--glow": "rgba(160,255,60,.85)",
    "--sh-bg": f"{NOISE} 0 0/120px,linear-gradient(180deg,#7b36a8,#43185f)",
    "--tp-bg": f"{NOISE} 0 0/120px,linear-gradient(180deg,#3a2150,#1d0e2b)", "--tp-fg": "#b6ff5a",
    "--dp-bg": f"{NOISE} 0 0/120px,linear-gradient(180deg,#3e7d1a,#1d4a0b)",
    "--fb-bg": f"{NOISE} 0 0/120px,radial-gradient(circle at 40% 30%,#3c6d22,#15300a)",
    "--ring": f"{cracks()} center/260% no-repeat,radial-gradient(circle,#132a0a,#0a1606)", "--ring-bd": "#3b1a52",
    "--knob": f"{VEINS} center/100% no-repeat,radial-gradient(circle at 35% 30%,#8fd84d,#2e6b14 72%)",
    "--knob-on": f"{VEINS} center/100% no-repeat,radial-gradient(circle at 35% 30%,#c8ff7a,#5fae22 72%)",
    "--knob-bd": "#2a0f3d",
    "--fy": "#c6ff5a", "--fbb": "#ff7b3a", "--fa": "#7affd6", "--fx": "#d38bff",
    "--muted": "#b9e39a", "--menu-bg": "rgba(12,20,6,.72)",
}, extra="""
[data-th=hulk] .ctl.on{transform:scale(.9) rotate(-1.5deg)}
[data-th=hulk] .touchpad.on{transform:scale(.96) rotate(-.6deg)}
[data-th=hulk] #deco .d2{animation:hulk-flicker 3.4s ease-in-out infinite}
@keyframes hulk-flicker{0%,100%{opacity:.55}40%{opacity:1}60%{opacity:.7}}
[data-th=hulk] .shoulder,[data-th=hulk] .tp-brand{text-shadow:0 2px 0 #000}
""")

THEMES["thor"] = dict(vars={
    "--bg": "radial-gradient(60% 50% at 72% 18%,#425684 0%,transparent 62%),radial-gradient(50% 45% at 18% 30%,#2b3759 0%,transparent 60%),linear-gradient(180deg,#151c30 0%,#0a0f1c 60%,#06080f 100%)",
    "--deco1": "radial-gradient(30% 22% at 20% 18%,rgba(200,215,240,.13),transparent 70%),radial-gradient(34% 20% at 55% 10%,rgba(200,215,240,.11),transparent 70%),radial-gradient(26% 18% at 85% 30%,rgba(200,215,240,.10),transparent 70%),radial-gradient(40% 25% at 40% 32%,rgba(150,170,210,.08),transparent 70%)",
    "--deco2": f"{lightning()} center/cover no-repeat",
    "--deco3": f"{rune_band()} center bottom/100% 22px no-repeat",
    "--acc": "#5aa9ff", "--acc2": "#c0262b",
    "--disp": "'Avenir Next','Optima','Segoe UI',serif",
    "--c-bg": f"{NOISE} 0 0/140px,linear-gradient(180deg,#c3ccda 0%,#838d9e 48%,#4c5465 100%)",
    "--c-bd": "#1e2533", "--c-fg": "#0e1420",
    "--c-sh": "inset 0 1px 0 rgba(255,255,255,.65),inset 0 -3px 5px rgba(0,0,0,.35),0 6px 18px rgba(0,0,0,.6)",
    "--c-on": "linear-gradient(180deg,#e4f2ff,#86beff)", "--c-on-bd": "#e8f4ff", "--glow": "rgba(140,200,255,.95)",
    "--sh-bg": f"{NOISE} 0 0/140px,linear-gradient(180deg,#d1343a,#7d1218)",
    "--tp-bg": f"{rune_band()} center/92% 40% no-repeat,linear-gradient(180deg,#2a3550,#141b2c)", "--tp-fg": "#d8ecff",
    "--dp-bg": f"{NOISE} 0 0/140px,linear-gradient(180deg,#9aa4b4,#596274)", "--arrow": "#141b2c",
    "--fb-bg": "radial-gradient(circle at 40% 30%,#3a4660,#141b2c)",
    "--ring": f"{rune_ring()} center/100% no-repeat,radial-gradient(circle,#0e1424,#1b2338)", "--ring-bd": "#8fb6e0",
    "--knob": "radial-gradient(circle at 35% 28%,#f2f6fb,#9aa6b8 50%,#4d5668 100%)",
    "--knob-on": "radial-gradient(circle at 35% 28%,#ffffff,#b6d9ff 50%,#5a86c0 100%)",
    "--knob-deco": "repeating-conic-gradient(rgba(30,40,60,.35) 0 3deg,transparent 3deg 22.5deg)",
    "--fy": "#ffd36b", "--fbb": "#ff5a4f", "--fa": "#8fd0ff", "--fx": "#c9b6ff",
    "--muted": "#a9bad6", "--menu-bg": "rgba(8,12,24,.7)",
}, extra="""
[data-th=thor] .shoulder{color:#fff;text-shadow:0 1px 2px rgba(0,0,0,.6)}
[data-th=thor] #deco .d1{animation:thor-clouds 40s ease-in-out infinite alternate}
@keyframes thor-clouds{from{transform:translateX(-3%)}to{transform:translateX(3%)}}
[data-th=thor] #deco .d2{opacity:0;animation:thor-flash 7s linear infinite}
@keyframes thor-flash{0%,86%,100%{opacity:0}87%{opacity:1}88%{opacity:.2}89.5%{opacity:.95}92%{opacity:0}}
[data-th=thor] #pad::after{content:"";position:absolute;inset:0;pointer-events:none;background:rgba(190,220,255,.0);animation:thor-sky 7s linear infinite}
@keyframes thor-sky{0%,86%,100%{background:rgba(190,220,255,0)}87%{background:rgba(190,220,255,.12)}89.5%{background:rgba(190,220,255,.08)}92%{background:rgba(190,220,255,0)}}
[data-th=thor] .stick.live .ring{box-shadow:0 0 calc(var(--k)*8) rgba(140,200,255,.9),inset 0 0 calc(var(--k)*6) rgba(140,200,255,.4)}
""")

THEMES["batman"] = dict(vars={
    "--bg": "radial-gradient(45% 75% at 50% 125%,rgba(255,226,140,.14),transparent 70%),linear-gradient(180deg,#0c0e16 0%,#07080d 70%,#040406 100%)",
    "--deco1": f"{skyline()} center bottom/100% 58% no-repeat",
    "--deco2": f"{bats()} center/cover no-repeat,radial-gradient(circle at 25% 30%,rgba(255,250,225,.95) 0 2.6%,rgba(255,240,190,.22) 3.6%,transparent 13%),linear-gradient(104deg,transparent 46%,rgba(255,235,160,.05) 49%,rgba(255,235,160,.09) 50%,rgba(255,235,160,.05) 51%,transparent 54%)",
    "--deco3": "repeating-linear-gradient(100deg,transparent 0 7px,rgba(170,190,255,.04) 7px 8px) 0 0/200% 200%",
    "--acc": "#f5c518", "--acc2": "#8a6d0a",
    "--disp": "'Avenir Next Condensed','Arial Narrow','Segoe UI',sans-serif",
    "--c-bg": f"{NOISE} 0 0/120px,linear-gradient(180deg,#262830,#121318)",
    "--c-bd": "rgba(245,197,24,.4)", "--c-fg": "#f5c518",
    "--c-sh": "inset 0 1px 0 rgba(255,255,255,.08),inset 0 -2px 4px rgba(0,0,0,.6),0 8px 22px rgba(0,0,0,.75)",
    "--c-on": "linear-gradient(180deg,#ffd43b,#c79b0c)", "--c-on-bd": "#fff3b0", "--glow": "rgba(245,197,24,.75)",
    "--sh-bg": "repeating-linear-gradient(45deg,#1b1c22 0 3px,#121318 3px 6px)",
    "--tp-bg": "repeating-linear-gradient(45deg,#17181e 0 3px,#0f1014 3px 6px)", "--tp-fg": "#f5c518",
    "--dp-bg": "linear-gradient(180deg,#24262e,#121318)", "--arrow": "#f5c518",
    "--fb-bg": "radial-gradient(circle at 40% 30%,#22242c,#0c0d11)",
    "--ring": "radial-gradient(circle,#0b0c10 0 64%,rgba(245,197,24,.35) 65%,#0b0c10 67%)", "--ring-bd": "rgba(245,197,24,.35)",
    "--knob": "radial-gradient(circle at 35% 25%,rgba(255,255,255,.12),transparent 50%),repeating-linear-gradient(45deg,#1d1e24 0 3px,#121318 3px 6px)",
    "--knob-on": "radial-gradient(circle at 35% 25%,rgba(255,255,255,.2),transparent 50%),repeating-linear-gradient(45deg,#3b3210 0 3px,#221c08 3px 6px)",
    "--knob-bd": "rgba(245,197,24,.55)",
    "--fy": "#f5c518", "--fbb": "#f5c518", "--fa": "#f5c518", "--fx": "#f5c518",
    "--muted": "#a59a6c", "--menu-bg": "rgba(5,5,8,.8)",
}, extra="""
[data-th=batman] .ctl.on{color:#111}
[data-th=batman] .fb{border-color:rgba(245,197,24,.6)}
[data-th=batman] .fb.on{background:linear-gradient(180deg,#ffd43b,#c79b0c);color:#111}
[data-th=batman] #deco .d3{animation:bat-rain .6s linear infinite}
@keyframes bat-rain{from{background-position:0 0}to{background-position:-30px 120px}}
[data-th=batman] .tp-brand{letter-spacing:.35em}
""")

THEMES["barbie"] = dict(vars={
    "--bg": "radial-gradient(60% 60% at 20% 15%,rgba(255,255,255,.35),transparent 60%),radial-gradient(70% 70% at 90% 100%,rgba(176,92,255,.45),transparent 65%),linear-gradient(160deg,#ff6fbf 0%,#e8268f 48%,#b3166d 100%)",
    "--deco1": f"{sparkles()} center/cover no-repeat",
    "--deco2": f"{HEART} 0 0/34px 34px",
    "--deco3": "linear-gradient(180deg,rgba(255,255,255,.22),transparent 32%),radial-gradient(ellipse at center,transparent 55%,rgba(120,0,60,.35))",
    "--acc": "#ff2d95", "--acc2": "#b05cff",
    "--disp": "'Arial Rounded MT Bold','Avenir Next','Segoe UI',sans-serif",
    "--c-bg": "radial-gradient(120% 60% at 50% 0%,rgba(255,255,255,.95),rgba(255,255,255,0) 60%),linear-gradient(180deg,#ffffff 0%,#ffd8ee 55%,#ffb0db 100%)",
    "--c-bd": "#ffffff", "--c-fg": "#d0186f",
    "--c-sh": "inset 0 -3px 6px rgba(224,33,138,.28),inset 0 2px 0 #fff,0 6px 16px rgba(120,0,60,.35)",
    "--c-on": "linear-gradient(180deg,#ff74c0,#e8268f)", "--c-on-bd": "#fff", "--glow": "rgba(255,255,255,.95)",
    "--sh-bg": "radial-gradient(120% 60% at 50% 0%,rgba(255,255,255,.55),rgba(255,255,255,0) 60%),linear-gradient(180deg,#ff8fd0,#ff3fa4)",
    "--tp-bg": f"{HEART} 0 0/22px 22px,radial-gradient(120% 70% at 50% 0%,rgba(255,255,255,.6),transparent 60%),linear-gradient(180deg,#ffc4e5,#ff7fc6)", "--tp-fg": "#ffffff",
    "--fb-bg": "radial-gradient(circle at 38% 28%,#ffffff 0 30%,#ffe3f2 60%,#ffc0e2)",
    "--ring": "radial-gradient(circle,rgba(255,255,255,.18) 0 60%,rgba(255,255,255,.4) 66%,rgba(255,255,255,.1) 70%)", "--ring-bd": "rgba(255,255,255,.8)",
    "--knob": "radial-gradient(circle at 35% 30%,#ffffff 0 14%,#ffe6f3 38%,#f7b9da 70%,#e991c1)",
    "--knob-on": "radial-gradient(circle at 35% 30%,#fff 0 14%,#ff9ed2 45%,#e8268f)",
    "--knob-bd": "#fff",
    "--fy": "#ff2d95", "--fbb": "#a855f7", "--fa": "#20b8cc", "--fx": "#ff6fb5",
    "--muted": "rgba(255,255,255,.92)", "--menu-bg": "rgba(150,10,80,.45)",
}, extra="""
[data-th=barbie] .shoulder{color:#fff;text-shadow:0 1px 2px rgba(150,0,70,.5)}
[data-th=barbie] .ctl.on{color:#fff}
[data-th=barbie] .thumb,[data-th=barbie] .home{color:#d0186f;text-shadow:none}
[data-th=barbie] .small svg{color:#d0186f}
[data-th=barbie] .small em,[data-th=barbie] .thumb{text-shadow:0 1px 2px rgba(120,0,60,.5)}
[data-th=barbie] #deco .d1{animation:bb-twinkle 2.8s ease-in-out infinite alternate}
@keyframes bb-twinkle{from{opacity:.45}to{opacity:1}}
[data-th=barbie] #deco .d2{-webkit-mask:radial-gradient(70% 80% at 50% 50%,transparent 35%,#000);mask:radial-gradient(70% 80% at 50% 50%,transparent 35%,#000)}
[data-th=barbie] .fb svg{filter:none}
[data-th=barbie] .tp-brand{text-shadow:0 2px 6px rgba(200,0,100,.5)}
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
