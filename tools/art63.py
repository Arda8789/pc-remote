"""v6.3 tema çizimleri: yumuşak, katmanlı, bulanıklık/gradyan ile (low-poly değil).

Kuzey ışıkları, okyanus, lav, sakura, cyberpunk, kış/yılbaşı, GTA VI (Leonida günbatımı),
kanat çırpan yarasalar, yeni Spider-Man ve Galatasaray parçaları.
"""
import math
import random


def _q(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def doc(body, vb, par="xMidYMid slice"):
    return f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='{vb}' preserveAspectRatio='{par}'>{body}</svg>"


def wave_path(x0, x1, y, amp, n, seed, step=40):
    random.seed(seed)
    pts = []
    ph = [random.uniform(0, 6.28) for _ in range(3)]
    x = x0
    while x <= x1 + step:
        yy = y + amp * (math.sin(x / 140 * n + ph[0]) * .6 + math.sin(x / 61 + ph[1]) * .3 + math.sin(x / 23 + ph[2]) * .1)
        pts.append((x, yy))
        x += step
    return pts


def smooth(pts):
    """Catmull-Rom → kübik Bezier: pürüzsüz eğri."""
    d = f"M{_q(pts[0][0])} {_q(pts[0][1])}"
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f"C{_q(c1[0])} {_q(c1[1])} {_q(c2[0])} {_q(c2[1])} {_q(p2[0])} {_q(p2[1])}"
    return d


# ================================================================== yıldızlar (parıldayan)
def stars(n=120, seed=3, w=800, h=400, col="#fff", twinkle=True):
    random.seed(seed)
    b = ""
    for i in range(n):
        x, y, r = random.uniform(0, w), random.uniform(0, h), random.choice((.5, .6, .7, .8, 1, 1.2, 1.5))
        op = random.uniform(.3, 1)
        anim = ""
        if twinkle and i % 4 == 0:
            d = random.uniform(1.8, 4.5)
            anim = f"<animate attributeName='opacity' values='{op:.2f};.1;{op:.2f}' dur='{d:.1f}s' begin='{random.uniform(0, 3):.1f}s' repeatCount='indefinite'/>"
        b += f"<circle cx='{x:.0f}' cy='{y:.0f}' r='{r}' fill='{col}' opacity='{op:.2f}'>{anim}</circle>"
    return doc(b, f"0 0 {w} {h}")


# ================================================================== Kuzey ışıkları
def aurora_curtain(seed=1, cols=("#3dffb0", "#22d3ee", "#a855f7"), y=150, amp=40):
    """Perde gibi sarkan aurora: alt kenarı parlak, yukarı doğru sönen dikey ışınlar, bulanık."""
    random.seed(seed)
    gid = f"a{seed}"
    b = (f"<defs><linearGradient id='{gid}' x1='0' y1='1' x2='0' y2='0'><stop offset='0' stop-color='{cols[0]}' stop-opacity='0'/>"
         f"<stop offset='.08' stop-color='{cols[0]}' stop-opacity='.95'/><stop offset='.35' stop-color='{cols[1]}' stop-opacity='.55'/>"
         f"<stop offset='.75' stop-color='{cols[2]}' stop-opacity='.22'/><stop offset='1' stop-color='{cols[2]}' stop-opacity='0'/></linearGradient>"
         f"<filter id='b{gid}' x='-10%' y='-30%' width='120%' height='160%'><feGaussianBlur stdDeviation='9'/></filter>"
         f"<filter id='r{gid}' x='-10%' y='-30%' width='120%' height='160%'><feGaussianBlur stdDeviation='1.6 14'/></filter></defs>")
    base = wave_path(-60, 860, y, amp, 2.2, seed, 30)
    top = [(x, yy - 170 - 40 * math.sin(x / 90 + seed)) for x, yy in base]
    d = smooth(base) + "L" + "L".join(f"{_q(x)} {_q(yy)}" for x, yy in reversed(top)) + "Z"
    b += f"<path d='{d}' fill='url(#{gid})' filter='url(#b{gid})'/>"
    # dikey ışın çizgileri
    rays = ""
    for x, yy in base[::1]:
        for k in range(3):
            xx = x + random.uniform(-14, 14)
            hh = random.uniform(70, 190)
            rays += f"<rect x='{_q(xx)}' y='{_q(yy - hh)}' width='{random.uniform(1.5, 4):.1f}' height='{_q(hh)}' fill='url(#{gid})' opacity='{random.uniform(.25, .8):.2f}'/>"
    b += f"<g filter='url(#r{gid})'>{rays}</g>"
    return doc(b, "0 0 800 400")


def mountains_snow():
    """Karlı dağ silueti + çam ormanı + göl yansıması için koyu taban."""
    random.seed(12)
    far = wave_path(-20, 820, 300, 34, 3, 5, 25)
    far = [(x, y - 40 * abs(math.sin(x / 130))) for x, y in far]
    near = wave_path(-20, 820, 330, 26, 4, 8, 20)
    b = ("<defs><linearGradient id='m1' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#3a4c78'/><stop offset='1' stop-color='#0b1226'/></linearGradient>"
         "<linearGradient id='m2' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#1a2546'/><stop offset='1' stop-color='#050914'/></linearGradient>"
         "<linearGradient id='sn' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#e8f6ff'/><stop offset='1' stop-color='#9fd8ff' stop-opacity='0'/></linearGradient></defs>")
    b += f"<path d='{smooth(far)}V400H-20Z' fill='url(#m1)'/>"
    # zirve karları
    for x, y in far[2::6]:
        b += f"<path d='M{_q(x - 26)} {_q(y + 22)}Q{_q(x - 8)} {_q(y + 4)} {_q(x)} {_q(y - 2)}Q{_q(x + 10)} {_q(y + 6)} {_q(x + 28)} {_q(y + 24)}Q{_q(x + 4)} {_q(y + 14)} {_q(x - 26)} {_q(y + 22)}Z' fill='url(#sn)' opacity='.75'/>"
    b += f"<path d='{smooth(near)}V400H-20Z' fill='url(#m2)'/>"
    # çamlar
    x = -10
    while x < 820:
        h = random.uniform(16, 38)
        y = 352 + random.uniform(-6, 8)
        tr = ""
        for k in range(4):
            yy = y - h * k / 4
            w = h * (.42 - k * .08)
            tr += f"M{_q(x - w)} {_q(yy)}Q{_q(x)} {_q(yy - h * .32)} {_q(x)} {_q(yy - h * .36)}Q{_q(x)} {_q(yy - h * .32)} {_q(x + w)} {_q(yy)}Z"
        b += f"<path d='{tr}' fill='#03060e'/>"
        x += random.uniform(7, 15)
    b += "<rect y='352' width='800' height='48' fill='#03060e'/>"
    return doc(b, "0 0 800 400", "xMidYMax slice")


# ================================================================== Okyanus
def light_rays():
    random.seed(31)
    b = ("<defs><linearGradient id='r' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#d8fbff' stop-opacity='.55'/>"
         "<stop offset='.6' stop-color='#7fe3ff' stop-opacity='.12'/><stop offset='1' stop-color='#7fe3ff' stop-opacity='0'/></linearGradient>"
         "<filter id='f' x='-20%' y='-5%' width='140%' height='110%'><feGaussianBlur stdDeviation='7'/></filter></defs><g filter='url(#f)'>")
    for i in range(9):
        x = 60 + i * 85 + random.uniform(-25, 25)
        w = random.uniform(16, 46)
        sk = random.uniform(80, 170)
        b += f"<path d='M{_q(x)} -10H{_q(x + w)}L{_q(x + w + sk + w)} 420H{_q(x + sk)}Z' fill='url(#r)' opacity='{random.uniform(.35, .9):.2f}'/>"
    return doc(b + "</g>", "0 0 800 400")


def caustics():
    return doc("<filter id='c' x='0' y='0' width='100%' height='100%'><feTurbulence type='fractalNoise' baseFrequency='.018 .03' numOctaves='2' seed='4' stitchTiles='stitch'/>"
               "<feColorMatrix values='0 0 0 0 .75  0 0 0 0 .97  0 0 0 0 1  0 0 0 -9 5.2'/><feGaussianBlur stdDeviation='.6'/></filter>"
               "<rect width='420' height='420' filter='url(#c)'/>", "0 0 420 420", "none")


def bubbles(seed=5, n=26, tile=420):
    random.seed(seed)
    b = ("<defs><radialGradient id='bb' cx='.35' cy='.3' r='.7'><stop offset='0' stop-color='#fff' stop-opacity='.95'/>"
         "<stop offset='.25' stop-color='#cff7ff' stop-opacity='.25'/><stop offset='.8' stop-color='#9fefff' stop-opacity='.08'/>"
         "<stop offset='1' stop-color='#e8fdff' stop-opacity='.65'/></radialGradient></defs>")
    for _ in range(n):
        r = random.choice((1.5, 2, 2.5, 3, 4, 5, 7, 9))
        x, y = random.uniform(0, tile), random.uniform(0, tile)
        b += f"<circle cx='{x:.0f}' cy='{y:.0f}' r='{r}' fill='url(#bb)' opacity='{random.uniform(.45, 1):.2f}'/>"
    return doc(b, f"0 0 {tile} {tile}", "none")


def seabed():
    random.seed(41)
    b = ("<defs><linearGradient id='s' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#05304a'/><stop offset='1' stop-color='#010b16'/></linearGradient>"
         "<linearGradient id='k' x1='0' y1='1' x2='0' y2='0'><stop offset='0' stop-color='#03141f'/><stop offset='1' stop-color='#0a4058'/></linearGradient></defs>")
    # yosunlar
    for i in range(26):
        x = random.uniform(0, 800)
        h = random.uniform(40, 120)
        bend = random.uniform(-26, 26)
        w = random.uniform(3, 7)
        b += (f"<path d='M{_q(x)} 400C{_q(x + bend)} {_q(400 - h * .4)} {_q(x - bend)} {_q(400 - h * .7)} {_q(x + bend * .6)} {_q(400 - h)}"
              f"C{_q(x - bend + w)} {_q(400 - h * .7)} {_q(x + bend + w)} {_q(400 - h * .4)} {_q(x + w * 2)} 400Z' fill='url(#k)' opacity='{random.uniform(.6, 1):.2f}'>"
              f"<animateTransform attributeName='transform' type='skewX' values='0;{random.uniform(2, 5):.1f};0;{-random.uniform(2, 5):.1f};0' dur='{random.uniform(5, 9):.1f}s' repeatCount='indefinite'/></path>")
    ground = wave_path(-20, 820, 372, 12, 3, 9, 30)
    b += f"<path d='{smooth(ground)}V400H-20Z' fill='url(#s)'/>"
    # kayalar
    for i in range(7):
        x = random.uniform(0, 800)
        r = random.uniform(18, 40)
        b += f"<ellipse cx='{x:.0f}' cy='{_q(392 - r * .2)}' rx='{_q(r * 1.4)}' ry='{_q(r * .7)}' fill='#021422'/>"
    return doc(b, "0 0 800 400", "xMidYMax slice")


def fish_school():
    random.seed(77)
    f = "M0 0C6-5 16-5 22 0C16 5 6 5 0 0ZM22 0L29-5L28 0L29 5Z"
    b = ""
    for i in range(14):
        x, y = random.uniform(0, 260), random.uniform(0, 90)
        s = random.uniform(.5, 1)
        b += f"<path transform='translate({x:.0f} {y:.0f}) scale({s:.2f})' d='{f}' fill='#bdf3ff' opacity='{random.uniform(.25, .5):.2f}'/>"
    return doc(b, "0 0 300 100", "xMidYMid meet")


# ================================================================== Lav / volkan
def lava_cracks(seed=8, w=800, h=400, n=26):
    random.seed(seed)
    paths = []
    for _ in range(n):
        x, y = random.uniform(0, w), random.uniform(0, h)
        pts = [(x, y)]
        a = random.uniform(0, 6.28)
        for k in range(random.randint(5, 10)):
            a += random.uniform(-.7, .7)
            ln = random.uniform(18, 46)
            x, y = x + math.cos(a) * ln, y + math.sin(a) * ln
            pts.append((x, y))
        paths.append(smooth(pts))
    d = "".join(paths)
    b = ("<defs><filter id='g' x='-20%' y='-20%' width='140%' height='140%'><feGaussianBlur stdDeviation='6'/></filter>"
         "<filter id='g2' x='-20%' y='-20%' width='140%' height='140%'><feGaussianBlur stdDeviation='2'/></filter></defs>"
         f"<path d='{d}' fill='none' stroke='#ff3d00' stroke-width='12' stroke-opacity='.55' filter='url(#g)' stroke-linecap='round'/>"
         f"<path d='{d}' fill='none' stroke='#ff7a1a' stroke-width='4.5' filter='url(#g2)' stroke-linecap='round'/>"
         f"<path d='{d}' fill='none' stroke='#ffe08a' stroke-width='1.4' stroke-linecap='round'/>")
    return doc(b, f"0 0 {w} {h}")


def basalt():
    return doc("<filter id='n' x='0' y='0' width='100%' height='100%'><feTurbulence type='fractalNoise' baseFrequency='.012 .02' numOctaves='4' seed='9' stitchTiles='stitch'/>"
               "<feColorMatrix values='0 0 0 0 .07  0 0 0 0 .045  0 0 0 0 .04  0 0 0 -2.4 1.9'/></filter><rect width='600' height='600' filter='url(#n)'/>", "0 0 600 600", "none")


def lava_river():
    pts = wave_path(-40, 1240, 360, 10, 3, 17, 30)
    top = smooth(pts)
    b = ("<defs><linearGradient id='l' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#fff1a8'/><stop offset='.25' stop-color='#ffb020'/>"
         "<stop offset='.6' stop-color='#ff4d00'/><stop offset='1' stop-color='#8a1300'/></linearGradient>"
         "<filter id='h' x='-5%' y='-80%' width='110%' height='260%'><feGaussianBlur stdDeviation='14'/></filter>"
         "<filter id='c' x='0' y='0' width='100%' height='100%'><feTurbulence type='fractalNoise' baseFrequency='.03 .09' numOctaves='2' seed='3' stitchTiles='stitch'/>"
         "<feColorMatrix values='0 0 0 0 .1 0 0 0 0 .02 0 0 0 0 0 0 0 0 -3 1.7'/></filter></defs>"
         f"<path d='{top}V400H-40Z' fill='#ff5a00' filter='url(#h)' opacity='.8'/>"
         f"<path d='{top}V400H-40Z' fill='url(#l)'/>"
         "<rect y='330' width='1200' height='70' filter='url(#c)' opacity='.85'/>")
    return doc(b, "0 0 1200 400", "none")


def embers(seed=14, n=40, tile=420):
    random.seed(seed)
    b = ("<defs><radialGradient id='e'><stop offset='0' stop-color='#fff4c2'/><stop offset='.35' stop-color='#ffb020'/>"
         "<stop offset='1' stop-color='#ff4000' stop-opacity='0'/></radialGradient></defs>")
    for _ in range(n):
        r = random.choice((1.2, 1.6, 2, 2.6, 3.4))
        b += f"<circle cx='{random.uniform(0, tile):.0f}' cy='{random.uniform(0, tile):.0f}' r='{r * 2.2:.1f}' fill='url(#e)' opacity='{random.uniform(.45, 1):.2f}'/>"
    return doc(b, f"0 0 {tile} {tile}", "none")


def volcano():
    b = ("<defs><linearGradient id='v' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#2a0f0a'/><stop offset='1' stop-color='#0b0403'/></linearGradient>"
         "<radialGradient id='glw' cx='.5' cy='0' r='.6'><stop offset='0' stop-color='#ff6a00' stop-opacity='.85'/><stop offset='1' stop-color='#ff2a00' stop-opacity='0'/></radialGradient>"
         "<filter id='bl'><feGaussianBlur stdDeviation='3'/></filter></defs>"
         "<ellipse cx='400' cy='150' rx='190' ry='120' fill='url(#glw)'/>"
         "<path d='M80 400C190 330 290 210 352 158C362 150 372 152 382 158L398 150L418 158C430 152 440 150 450 158C512 210 612 330 720 400Z' fill='url(#v)'/>"
         "<path d='M392 160C386 200 400 230 388 270C380 300 396 330 384 380' stroke='#ff7a1a' stroke-width='5' fill='none' filter='url(#bl)'/>"
         "<path d='M392 160C386 200 400 230 388 270C380 300 396 330 384 380' stroke='#ffd27a' stroke-width='1.6' fill='none'/>"
         "<path d='M420 162C432 196 424 222 440 250C452 272 446 300 462 330' stroke='#ff5a00' stroke-width='4' fill='none' filter='url(#bl)' opacity='.8'/>")
    return doc(b, "0 0 800 400", "xMidYMax slice")


# ================================================================== Sakura
def blossom(x, y, s, rot, op=1):
    petal = "M0 0C-5-6-6-14-2-19C0-17.5 0-17.5 2-19C6-14 5-6 0 0Z"
    p = "".join(f"<path d='{petal}' transform='rotate({k * 72})' fill='url(#pt)'/>" for k in range(5))
    c = "".join(f"<line x1='0' y1='0' x2='{_q(5.5 * math.cos(math.radians(k * 36 + 18)))}' y2='{_q(5.5 * math.sin(math.radians(k * 36 + 18)))}' stroke='#c2185b' stroke-width='.6'/>" for k in range(10))
    return (f"<g transform='translate({_q(x)} {_q(y)}) rotate({rot:.0f}) scale({s:.2f})' opacity='{op:.2f}'>{p}{c}"
            "<circle r='2.2' fill='#ffd54f'/></g>")


SAKURA_DEFS = ("<defs><radialGradient id='pt' cx='.5' cy='1' r='1.1'><stop offset='0' stop-color='#ff7fb0'/><stop offset='.45' stop-color='#ffc4dc'/>"
               "<stop offset='1' stop-color='#fff3f8'/></radialGradient>"
               "<linearGradient id='br' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#4a2a2e'/><stop offset='1' stop-color='#1d1013'/></linearGradient></defs>")


def sakura_branch(mirror=False):
    random.seed(55 if not mirror else 66)
    b = SAKURA_DEFS
    br = ("M-20 40C60 60 120 50 190 90C240 118 280 120 330 140C300 128 250 126 200 104C140 76 80 82 -20 70Z"
          "M120 62C150 30 170 14 210 2C182 22 160 40 136 70Z"
          "M220 104C250 80 280 74 310 60C290 80 262 96 236 112Z"
          "M60 58C70 90 64 120 80 150C60 124 54 96 48 62Z")
    b += f"<path d='{br}' fill='url(#br)'/>"
    spots = [(330, 140), (310, 60), (210, 2), (80, 150), (190, 90), (260, 118), (150, 70), (100, 64), (290, 128), (240, 96), (175, 30), (70, 110)]
    for (sx, sy) in spots:
        for k in range(random.randint(3, 6)):
            b += blossom(sx + random.uniform(-22, 22), sy + random.uniform(-16, 16), random.uniform(.55, 1.05), random.uniform(0, 360), random.uniform(.85, 1))
    for k in range(10):
        b += f"<ellipse cx='{random.uniform(40, 330):.0f}' cy='{random.uniform(10, 160):.0f}' rx='2.6' ry='3.6' fill='#ffb3cf' transform='rotate({random.uniform(0, 90):.0f})' opacity='.8'/>"
    tr = " transform='translate(360 0) scale(-1 1)'" if mirror else ""
    return f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='-20 -20 380 200'><g{tr}>{b}</g></svg>"


def petals_fall(seed=6, n=16, tile=420):
    random.seed(seed)
    b = ("<defs><linearGradient id='p' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#fff0f6'/><stop offset='1' stop-color='#ff8fb8'/></linearGradient></defs>")
    pet = "M0 0C4-6 12-6 14 0C12 5 5 7 0 0Z"
    for _ in range(n):
        x, y, s = random.uniform(0, tile), random.uniform(0, tile), random.uniform(.6, 1.3)
        r0 = random.uniform(0, 360)
        d = random.uniform(2.5, 5)
        b += (f"<g transform='translate({x:.0f} {y:.0f}) scale({s:.2f})'><path d='{pet}' fill='url(#p)' opacity='{random.uniform(.6, 1):.2f}'>"
              f"<animateTransform attributeName='transform' type='rotate' values='{r0:.0f};{r0 + 180:.0f};{r0 + 360:.0f}' dur='{d:.1f}s' repeatCount='indefinite'/></path></g>")
    return doc(b, f"0 0 {tile} {tile}", "none")


def fuji_moon():
    b = ("<defs><radialGradient id='mo' cx='.5' cy='.5' r='.5'><stop offset='0' stop-color='#fff8f0'/><stop offset='.7' stop-color='#ffe6ee'/><stop offset='1' stop-color='#ffd0e0' stop-opacity='0'/></radialGradient>"
         "<linearGradient id='fj' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#6b4a8a'/><stop offset='1' stop-color='#2a1d44'/></linearGradient>"
         "<linearGradient id='sn' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#fff'/><stop offset='1' stop-color='#f3d9ff'/></linearGradient>"
         "<linearGradient id='hz' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#ffc6dd' stop-opacity='0'/><stop offset='1' stop-color='#ffc6dd' stop-opacity='.55'/></linearGradient></defs>"
         "<circle cx='560' cy='120' r='70' fill='url(#mo)'/>"
         "<path d='M150 400C250 360 330 290 380 236C392 224 408 224 420 236C470 290 550 360 650 400Z' fill='url(#fj)'/>"
         "<path d='M352 266C366 250 378 238 386 232C394 226 406 226 414 232C422 238 434 250 448 266C436 262 430 274 420 268C410 280 404 268 398 276C392 266 384 280 376 268C368 276 362 262 352 266Z' fill='url(#sn)'/>"
         "<rect y='300' width='800' height='100' fill='url(#hz)'/>"
         "<path d='M-20 400C100 370 200 360 300 372C420 386 520 360 640 362C720 364 780 376 820 386V400Z' fill='#2c1c3a' opacity='.9'/>")
    return doc(b, "0 0 800 400", "xMidYMax slice")


# ================================================================== Cyberpunk
def neon_city():
    random.seed(88)
    cols = ("#fcee0a", "#00f0ff", "#ff2a6d", "#b026ff")
    b = ("<defs><filter id='gl' x='-50%' y='-50%' width='200%' height='200%'><feGaussianBlur stdDeviation='2.2' result='b'/>"
         "<feMerge><feMergeNode in='b'/><feMergeNode in='b'/><feMergeNode in='SourceGraphic'/></feMerge></filter>"
         "<linearGradient id='bd' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#1a0f2e'/><stop offset='1' stop-color='#07040e'/></linearGradient></defs>")
    neon = ""
    for layer, (base, hmin, hmax, op) in enumerate((("#140b26", 120, 260, .55), ("url(#bd)", 70, 200, 1))):
        x = -10
        while x < 810:
            w = random.randint(30, 70)
            h = random.randint(hmin, hmax)
            y = 330 - h
            b += f"<rect x='{x}' y='{y}' width='{w}' height='{h + 70}' fill='{base}' opacity='{op}'/>"
            if layer == 1:
                for wy in range(y + 10, 330, 8):
                    if random.random() < .5:
                        b += f"<rect x='{x + 4}' y='{wy}' width='{w - 8}' height='1.4' fill='{random.choice(cols)}' opacity='{random.uniform(.08, .3):.2f}'/>"
                if random.random() < .55:
                    c = random.choice(cols)
                    sw, sh = random.randint(10, 18), random.randint(26, 60)
                    sx, sy = x + random.randint(2, max(3, w - sw - 2)), y + random.randint(10, 60)
                    neon += f"<rect x='{sx}' y='{sy}' width='{sw}' height='{sh}' rx='2' fill='none' stroke='{c}' stroke-width='1.6'/>"
                    for k in range(random.randint(2, 4)):
                        neon += f"<rect x='{sx + 3}' y='{sy + 5 + k * 11}' width='{sw - 6}' height='5' fill='{c}' opacity='.85'/>"
                if random.random() < .3:
                    c = random.choice(cols)
                    neon += f"<path d='M{x} {y}H{x + w}' stroke='{c}' stroke-width='2'/>"
            x += w + random.randint(-3, 4)
    b += f"<g filter='url(#gl)'>{neon}</g>"
    return doc(b, "0 0 800 400", "xMidYMax slice")


def neon_grid():
    b = ("<defs><linearGradient id='f' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#ff2a6d' stop-opacity='0'/><stop offset='1' stop-color='#ff2a6d' stop-opacity='.9'/></linearGradient></defs>")
    for i in range(-14, 15):
        b += f"<line x1='{400 + i * 14}' y1='0' x2='{400 + i * 120}' y2='120' stroke='url(#f)' stroke-width='1.2'/>"
    for k in range(9):
        y = 120 * (k / 8) ** 1.8
        b += f"<line x1='-400' y1='{_q(y)}' x2='1200' y2='{_q(y)}' stroke='#ff2a6d' stroke-opacity='{.15 + .7 * k / 8:.2f}' stroke-width='1.2'/>"
    return doc(b, "0 0 800 120", "none")


def glitch_bars(seed=2):
    random.seed(seed)
    b = ""
    for _ in range(9):
        y = random.uniform(0, 400)
        h = random.uniform(2, 14)
        x = random.uniform(-100, 600)
        b += f"<rect x='{x:.0f}' y='{y:.0f}' width='{random.uniform(120, 420):.0f}' height='{h:.1f}' fill='{random.choice(('#00f0ff', '#ff2a6d', '#fcee0a'))}' opacity='{random.uniform(.25, .6):.2f}'/>"
    return doc(b, "0 0 800 400", "none")


# ================================================================== Kış / Yılbaşı
def snow(seed=1, n=70, tile=420, rmax=2.6, blur=False):
    random.seed(seed)
    b = ""
    if blur:
        b += "<defs><filter id='b'><feGaussianBlur stdDeviation='1.4'/></filter></defs><g filter='url(#b)'>"
    for _ in range(n):
        r = random.uniform(.8, rmax)
        b += f"<circle cx='{random.uniform(0, tile):.0f}' cy='{random.uniform(0, tile):.0f}' r='{r:.1f}' fill='#fff' opacity='{random.uniform(.5, 1):.2f}'/>"
    if blur:
        b += "</g>"
    return doc(b, f"0 0 {tile} {tile}", "none")


def string_lights(phase=0):
    random.seed(4)
    cols = ("#ff3b3b", "#ffd54f", "#3ddc84", "#40c4ff", "#ff6ec7")
    b = ("<defs><filter id='g' x='-100%' y='-100%' width='300%' height='300%'><feGaussianBlur stdDeviation='4'/></filter></defs>")
    wire = ""
    bulbs = ""
    for seg in range(4):
        x0, x1 = seg * 200, seg * 200 + 200
        sag = 34
        wire += f"M{x0} 6Q{x0 + 100} {6 + sag * 2} {x1} 6"
        for k in range(1, 8):
            t = k / 8
            x = x0 + (x1 - x0) * t
            y = 6 + 2 * sag * 2 * t * (1 - t)
            c = cols[(seg * 7 + k + phase) % len(cols)]
            on = (k + seg + phase) % 2 == 0
            dur = 1.6 + (k % 3) * .4
            anim = f"<animate attributeName='opacity' values='{'1;.25;1' if on else '.25;1;.25'}' dur='{dur}s' repeatCount='indefinite'/>"
            bulbs += (f"<g opacity='1'>{anim}<circle cx='{_q(x)}' cy='{_q(y + 9)}' r='9' fill='{c}' filter='url(#g)'/>"
                      f"<rect x='{_q(x - 2.2)}' y='{_q(y + 1)}' width='4.4' height='4' rx='1' fill='#2b2f36'/>"
                      f"<ellipse cx='{_q(x)}' cy='{_q(y + 9)}' rx='3.6' ry='5.2' fill='{c}'/><ellipse cx='{_q(x - 1)}' cy='{_q(y + 7.5)}' rx='1' ry='1.8' fill='#fff' opacity='.8'/></g>")
    b += f"<path d='{wire}' fill='none' stroke='#1b1f24' stroke-width='1.6'/>{bulbs}"
    return doc(b, "0 0 800 90", "none")


def winter_ground():
    random.seed(23)
    b = ("<defs><linearGradient id='s1' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#eaf4ff'/><stop offset='1' stop-color='#9cb8dc'/></linearGradient>"
         "<linearGradient id='s2' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#ffffff'/><stop offset='1' stop-color='#c4d8f2'/></linearGradient>"
         "<linearGradient id='tr' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#1c4a3a'/><stop offset='1' stop-color='#0b2219'/></linearGradient></defs>")
    far = wave_path(-20, 820, 330, 16, 2, 4, 30)
    b += f"<path d='{smooth(far)}V400H-20Z' fill='url(#s1)' opacity='.55'/>"
    for x in (40, 95, 150, 640, 700, 760, 520, 260):
        h = random.uniform(70, 120)
        y = 352
        tree = ""
        for k in range(5):
            yy = y - h * k / 5.2
            w = h * (.36 - k * .06)
            tree += (f"<path d='M{_q(x - w)} {_q(yy)}Q{_q(x - w * .3)} {_q(yy - h * .1)} {_q(x)} {_q(yy - h * .3)}Q{_q(x + w * .3)} {_q(yy - h * .1)} {_q(x + w)} {_q(yy)}"
                     f"Q{_q(x)} {_q(yy - h * .05)} {_q(x - w)} {_q(yy)}Z' fill='url(#tr)'/>"
                     f"<path d='M{_q(x - w * .9)} {_q(yy - 1)}Q{_q(x - w * .3)} {_q(yy - h * .08)} {_q(x)} {_q(yy - h * .25)}Q{_q(x + w * .3)} {_q(yy - h * .08)} {_q(x + w * .9)} {_q(yy - 1)}"
                     f"Q{_q(x + w * .3)} {_q(yy - h * .1)} {_q(x)} {_q(yy - h * .2)}Q{_q(x - w * .3)} {_q(yy - h * .1)} {_q(x - w * .9)} {_q(yy - 1)}Z' fill='#fff' opacity='.9'/>")
        b += tree
    near = wave_path(-20, 820, 360, 10, 3, 6, 25)
    b += f"<path d='{smooth(near)}V400H-20Z' fill='url(#s2)'/>"
    for _ in range(40):
        b += f"<circle cx='{random.uniform(0, 800):.0f}' cy='{random.uniform(365, 398):.0f}' r='{random.uniform(.6, 1.4):.1f}' fill='#fff'><animate attributeName='opacity' values='.2;1;.2' dur='{random.uniform(1.5, 4):.1f}s' begin='{random.uniform(0, 3):.1f}s' repeatCount='indefinite'/></circle>"
    return doc(b, "0 0 800 400", "xMidYMax slice")


def ornament(c1="#ff3b4e", c2="#8a0016"):
    return ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><defs>"
            f"<radialGradient id='o' cx='.38' cy='.32' r='.75'><stop offset='0' stop-color='#ffd0d6'/><stop offset='.2' stop-color='{c1}'/><stop offset='1' stop-color='{c2}'/></radialGradient>"
            "<linearGradient id='g' x1='0' y1='0' x2='1' y2='0'><stop offset='0' stop-color='#8a6a1e'/><stop offset='.5' stop-color='#ffe9a8'/><stop offset='1' stop-color='#8a6a1e'/></linearGradient></defs>"
            "<circle cx='50' cy='50' r='50' fill='url(#o)'/>"
            "<path d='M4 46C30 56 70 56 96 46' stroke='url(#g)' stroke-width='5' fill='none' opacity='.95'/>"
            "<path d='M6 60C30 70 70 70 94 60' stroke='#ffe9a8' stroke-width='1.2' fill='none' opacity='.7' stroke-dasharray='2 4'/>"
            "<ellipse cx='34' cy='28' rx='12' ry='7' fill='#fff' opacity='.55' transform='rotate(-30 34 28)'/></svg>")


def snowflake(c="#ffffff"):
    arm = ("<path d='M0 0V-40M0-14L-8-22M0-14L8-22M0-26L-6-32M0-26L6-32' stroke='%s' stroke-width='3' stroke-linecap='round' fill='none'/>" % c)
    b = "".join(f"<g transform='rotate({k * 60})'>{arm}</g>" for k in range(6))
    return f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='-50 -50 100 100'>{b}<circle r='4' fill='{c}'/></svg>"


# ================================================================== GTA VI: Leonida günbatımı
def vice_sunset():
    b = ("<defs><linearGradient id='sk' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#1b0b3a'/><stop offset='.35' stop-color='#5a1a6e'/>"
         "<stop offset='.6' stop-color='#d6336c'/><stop offset='.78' stop-color='#ff8a3d'/><stop offset='.86' stop-color='#ffcf6b'/><stop offset='.861' stop-color='#2b1450'/>"
         "<stop offset='1' stop-color='#120726'/></linearGradient>"
         "<linearGradient id='sun' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#fff3a8'/><stop offset='.5' stop-color='#ffb347'/><stop offset='1' stop-color='#ff4f8b'/></linearGradient>"
         "<radialGradient id='hl' cx='.5' cy='.5' r='.5'><stop offset='0' stop-color='#ffb38a' stop-opacity='.65'/><stop offset='1' stop-color='#ff4f8b' stop-opacity='0'/></radialGradient>"
         "<mask id='m'><rect width='800' height='400' fill='#fff'/>"
         + "".join(f"<rect x='0' y='{_q(260 + k * 10 + k * k * .9)}' width='800' height='{_q(2 + k * 1.2)}' fill='#000'/>" for k in range(7)) +
         "</mask></defs>"
         "<rect width='800' height='400' fill='url(#sk)'/>"
         "<ellipse cx='400' cy='300' rx='330' ry='150' fill='url(#hl)'/>"
         "<circle cx='400' cy='262' r='92' fill='url(#sun)' mask='url(#m)'/>")
    # uzak Vice City silueti
    random.seed(61)
    x = 60
    sil = ""
    while x < 740:
        w = random.randint(10, 26)
        h = random.randint(14, 70) * (1.3 if 300 < x < 500 else 1)
        sil += f"<rect x='{x}' y='{_q(344 - h)}' width='{w}' height='{_q(h)}'/>"
        if random.random() < .15:
            sil += f"<rect x='{x + w / 2 - .6:.1f}' y='{_q(344 - h - 14)}' width='1.2' height='14'/>"
        x += w + random.randint(0, 3)
    b += f"<g fill='#2a0f3f' opacity='.85'>{sil}</g>"
    # deniz yansıması
    random.seed(62)
    for k in range(16):
        y = 350 + k * 3.2
        w = 160 - k * 6 + random.uniform(-14, 14)
        b += f"<rect x='{_q(400 - w / 2 + random.uniform(-10, 10))}' y='{_q(y)}' width='{_q(w)}' height='1.4' fill='#ffb38a' opacity='{.75 - k * .04:.2f}'/>"
    return doc(b, "0 0 800 400", "xMidYMax slice")


def palm(x, base_y, h, lean, seed, fronds=9):
    random.seed(seed)
    tx, ty = x + lean, base_y - h
    trunk = (f"M{_q(x - 7)} {base_y}C{_q(x - 6 + lean * .2)} {_q(base_y - h * .4)} {_q(tx - 6)} {_q(ty + h * .3)} {_q(tx - 3)} {_q(ty)}"
             f"L{_q(tx + 3)} {_q(ty)}C{_q(tx + 4)} {_q(ty + h * .3)} {_q(x + 6 + lean * .2)} {_q(base_y - h * .4)} {_q(x + 7)} {base_y}Z")
    out = f"<path d='{trunk}' fill='#13061f'/>"
    for k in range(int(h / 9)):
        t = k / (h / 9)
        cx = x + lean * t * t
        cy = base_y - h * t
        out += f"<path d='M{_q(cx - 6 + t * 3)} {_q(cy)}q{_q(6 - t * 3)} -3 {_q(12 - t * 6)} 0' stroke='#2a1240' stroke-width='1.2' fill='none'/>"
    for f in range(fronds):
        a = math.radians(-180 + f * (360 / fronds) + random.uniform(-12, 12))
        ln = random.uniform(.55, .8) * h * .62
        droop = random.uniform(.35, .7) * ln
        ex = tx + math.cos(a) * ln
        ey = ty + math.sin(a) * ln * .45 + droop
        mx, my = tx + math.cos(a) * ln * .5, ty + math.sin(a) * ln * .35 - ln * .18
        out += f"<path d='M{_q(tx)} {_q(ty)}Q{_q(mx)} {_q(my)} {_q(ex)} {_q(ey)}' stroke='#13061f' stroke-width='2.4' fill='none' stroke-linecap='round'/>"
        # yaprakçıklar
        for s in range(1, 14):
            t = s / 14
            px = (1 - t) ** 2 * tx + 2 * (1 - t) * t * mx + t * t * ex
            py = (1 - t) ** 2 * ty + 2 * (1 - t) * t * my + t * t * ey
            dx = 2 * (1 - t) * (mx - tx) + 2 * t * (ex - mx)
            dy = 2 * (1 - t) * (my - ty) + 2 * t * (ey - my)
            dl = math.hypot(dx, dy) or 1
            nx, ny = -dy / dl, dx / dl
            L = (1 - abs(t - .4)) * ln * .2
            for sg in (1, -1):
                lx, ly = px + nx * L * sg + dx / dl * L * .5, py + ny * L * sg + dy / dl * L * .5 + L * .45
                out += f"<path d='M{_q(px)} {_q(py)}Q{_q((px + lx) / 2 + nx * sg * 2)} {_q((py + ly) / 2)} {_q(lx)} {_q(ly)}' stroke='#13061f' stroke-width='{_q(2.2 - t)}' fill='none' stroke-linecap='round'/>"
    out += f"<circle cx='{_q(tx - 3)}' cy='{_q(ty + 4)}' r='3' fill='#13061f'/><circle cx='{_q(tx + 3)}' cy='{_q(ty + 5)}' r='3' fill='#13061f'/>"
    return out


def palms(mirror=False):
    b = palm(70, 420, 330, 40, 3) + palm(170, 420, 250, 26, 5, 8) + palm(18, 420, 210, -10, 9, 8)
    tr = " transform='translate(320 0) scale(-1 1)'" if mirror else ""
    return f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='-60 40 380 380' preserveAspectRatio='xMidYMax meet'><g{tr}>{b}</g></svg>"


def birds():
    b = ""
    random.seed(8)
    for _ in range(6):
        x, y, s = random.uniform(0, 200), random.uniform(0, 60), random.uniform(.6, 1.1)
        b += (f"<path transform='translate({x:.0f} {y:.0f}) scale({s:.2f})' d='M0 0Q6-6 12 0Q18-6 24 0' stroke='#2a0f3f' stroke-width='2' fill='none'>"
              f"<animate attributeName='d' values='M0 0Q6-6 12 0Q18-6 24 0;M0 -4Q6 2 12 0Q18 2 24 -4;M0 0Q6-6 12 0Q18-6 24 0' dur='{random.uniform(.6, .9):.2f}s' repeatCount='indefinite'/></path>")
    return doc(b, "0 0 240 80", "xMidYMid meet")


# ================================================================== Batman: kanat çırpan yarasalar
def flapping_bats():
    random.seed(9)
    wing = "M0 0C-4-3-9-6-15-5C-19-4-24-6-28-10C-26-4-27 0-30 3C-25 1-21 3-19 7C-16 4-12 4-10 7C-8 4-4 3 0 4Z"
    b = ""
    for i in range(8):
        x, y = random.uniform(80, 720), random.uniform(50, 200)
        s = random.uniform(.45, 1.05)
        d = random.uniform(.28, .42)
        anim = (f"<animateTransform attributeName='transform' type='scale' values='1 1;1 .25;1 -.45;1 .25;1 1' dur='{d:.2f}s' "
                f"begin='{random.uniform(0, .4):.2f}s' repeatCount='indefinite'/>")
        b += (f"<g transform='translate({x:.0f} {y:.0f}) scale({s:.2f})'>"
              f"<g><path d='{wing}' fill='#05060a'/>{anim}</g>"
              f"<g transform='scale(-1 1)'><g><path d='{wing}' fill='#05060a'/>{anim}</g></g>"
              "<ellipse cx='0' cy='1.5' rx='2.4' ry='5' fill='#05060a'/><path d='M-2-2L-3-6L-0.8-3ZM2-2L3-6L.8-3Z' fill='#05060a'/></g>")
    return doc(b, "0 0 800 400")


# ================================================================== Spider-Man amblemi (premium)
def spider_emblem():
    from art62 import spider_chest
    return ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><defs><linearGradient id='r' x1='0' y1='0' x2='0' y2='1'>"
            "<stop offset='0' stop-color='#ff5a6e'/><stop offset='.5' stop-color='#e01a38'/><stop offset='1' stop-color='#7a0a1c'/></linearGradient></defs>"
            f"{spider_chest('url(#r)')}</svg>")


def neon_emblem():
    """Cyberpunk: neon altıgen + iç üçgen + tarama çizgileri."""
    hexp = " ".join(f"{50 + 40 * math.cos(math.radians(60 * i - 90)):.1f},{50 + 40 * math.sin(math.radians(60 * i - 90)):.1f}" for i in range(6))
    return ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><defs><filter id='g' x='-50%' y='-50%' width='200%' height='200%'>"
            "<feGaussianBlur stdDeviation='2.2' result='b'/><feMerge><feMergeNode in='b'/><feMergeNode in='b'/><feMergeNode in='SourceGraphic'/></feMerge></filter></defs>"
            f"<g filter='url(#g)' fill='none' stroke-linejoin='round'><polygon points='{hexp}' stroke='#fcee0a' stroke-width='2.4'/>"
            "<path d='M50 26L72 64H28Z' stroke='#00f0ff' stroke-width='2'/><path d='M50 40L61 59H39Z' stroke='#ff2a6d' stroke-width='1.6'/>"
            "<path d='M14 50H24M76 50H86M50 6V14' stroke='#fcee0a' stroke-width='1.6'/></g></svg>")


def sakura_flower_svg():
    return f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='-25 -25 50 50'>{SAKURA_DEFS}{blossom(0, 0, 1.15, 0)}</svg>"


def vi_mark():
    """Analog başlığı için 'VI' yazısı: günbatımı gradyanlı, beyaz konturlu."""
    return ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><defs><linearGradient id='v' x1='0' y1='0' x2='0' y2='1'>"
            "<stop offset='0' stop-color='#5fc8ff'/><stop offset='.35' stop-color='#9b5bff'/><stop offset='.65' stop-color='#ff4f8b'/><stop offset='1' stop-color='#ffb347'/></linearGradient></defs>"
            "<path d='M14 22H34L45 62L56 22H64L50 80H38Z' fill='url(#v)' stroke='#fff' stroke-width='3' stroke-linejoin='round'/>"
            "<path d='M68 22H86V80H68Z' fill='url(#v)' stroke='#fff' stroke-width='3' stroke-linejoin='round'/></svg>")


# ================================================================== Lav v2: akan lav şelaleleri, patlamalar, lav gölü
def volcano2():
    """Volkan: ağızdan yamaçlara süzülen akıcı lav şelaleleri (SMIL), arada patlamalar, duman."""
    random.seed(5)
    cx, cy = 400, 168
    b = ("<defs>"
         "<linearGradient id='rk' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#3a1a12'/><stop offset='.5' stop-color='#1e0c08'/><stop offset='1' stop-color='#0c0504'/></linearGradient>"
         "<linearGradient id='rkl' x1='0' y1='0' x2='1' y2='0'><stop offset='0' stop-color='#000' stop-opacity='.55'/><stop offset='.5' stop-color='#000' stop-opacity='0'/><stop offset='1' stop-color='#ff5a00' stop-opacity='.10'/></linearGradient>"
         "<linearGradient id='lv' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#fff3b0'/><stop offset='.25' stop-color='#ffb020'/><stop offset='.7' stop-color='#ff5a00'/><stop offset='1' stop-color='#d12a00'/></linearGradient>"
         "<radialGradient id='sky' cx='.5' cy='.42' r='.5'><stop offset='0' stop-color='#ff6a00' stop-opacity='.75'/><stop offset='.5' stop-color='#a31a00' stop-opacity='.25'/><stop offset='1' stop-color='#000' stop-opacity='0'/></radialGradient>"
         "<radialGradient id='fl' cx='.5' cy='.5' r='.5'><stop offset='0' stop-color='#fff6cc'/><stop offset='.3' stop-color='#ffb020' stop-opacity='.9'/><stop offset='1' stop-color='#ff3a00' stop-opacity='0'/></radialGradient>"
         "<radialGradient id='sm' cx='.5' cy='.5' r='.5'><stop offset='0' stop-color='#2a1510' stop-opacity='.85'/><stop offset='1' stop-color='#2a1510' stop-opacity='0'/></radialGradient>"
         "<filter id='gw' x='-30%' y='-10%' width='160%' height='120%'><feGaussianBlur stdDeviation='7'/></filter>"
         "<filter id='gs' x='-30%' y='-10%' width='160%' height='120%'><feGaussianBlur stdDeviation='2.2'/></filter>"
         "</defs>")
    b += "<ellipse cx='400' cy='170' rx='330' ry='190' fill='url(#sky)'/>"
    # duman bulutları (yavaşça yükselir)
    for i in range(6):
        x = cx + random.uniform(-60, 60)
        r = random.uniform(40, 80)
        d = random.uniform(9, 15)
        b += (f"<ellipse cx='{x:.0f}' cy='{cy - 30}' rx='{r:.0f}' ry='{r * .7:.0f}' fill='url(#sm)'>"
              f"<animate attributeName='cy' values='{cy - 20};{cy - 170}' dur='{d:.1f}s' begin='-{random.uniform(0, d):.1f}s' repeatCount='indefinite'/>"
              f"<animate attributeName='opacity' values='0;.9;0' dur='{d:.1f}s' begin='-{random.uniform(0, d):.1f}s' repeatCount='indefinite'/>"
              f"<animate attributeName='rx' values='{r * .6:.0f};{r * 1.5:.0f}' dur='{d:.1f}s' begin='-{random.uniform(0, d):.1f}s' repeatCount='indefinite'/></ellipse>")
    mount = (f"M20 410C120 360 220 290 300 230C330 206 350 186 362 {cy}C372 {cy - 6} 386 {cy - 4} 400 {cy - 2}C414 {cy - 4} 428 {cy - 6} 438 {cy}"
             "C450 186 470 206 500 230C580 290 680 360 780 410Z")
    b += f"<path d='{mount}' fill='url(#rk)'/><path d='{mount}' fill='url(#rkl)'/>"
    # yumuşak kaya sırtları (çatlak değil, gölge)
    for (x0, x1) in ((360, 250), (380, 300), (430, 520), (445, 600)):
        b += f"<path d='M{x0} {cy + 10}C{(x0 + x1) / 2 + random.uniform(-20, 20):.0f} {cy + 90} {x1 + random.uniform(-10, 10):.0f} 280 {x1 - 40 if x1 < 400 else x1 + 40} 380' stroke='#000' stroke-opacity='.28' stroke-width='10' fill='none' filter='url(#gw)'/>"
    # krater
    b += (f"<ellipse cx='{cx}' cy='{cy + 1}' rx='40' ry='7' fill='#ffcf6b' filter='url(#gs)'/>"
          f"<ellipse cx='{cx}' cy='{cy}' rx='34' ry='4.5' fill='#fff3b0'>"
          "<animate attributeName='opacity' values='.75;1;.8;1;.75' dur='2.4s' repeatCount='indefinite'/></ellipse>")
    # lav şelaleleri: kraterden yamaç boyunca aşağı
    streams = [
        (f"M{cx - 22} {cy + 2}C{cx - 40} {cy + 50} {cx - 70} {cy + 80} {cx - 90} {cy + 130}C{cx - 108} {cy + 172} {cx - 150} {cy + 200} {cx - 170} 400", 9, 4.2),
        (f"M{cx - 4} {cy + 3}C{cx - 10} {cy + 60} {cx + 6} {cy + 110} {cx - 8} {cy + 160}C{cx - 18} {cy + 196} {cx - 4} 220 {cx - 14} 400", 7, 3.4),
        (f"M{cx + 18} {cy + 2}C{cx + 36} {cy + 46} {cx + 54} {cy + 92} {cx + 82} {cy + 138}C{cx + 104} {cy + 176} {cx + 140} {cy + 206} {cx + 168} 400", 8, 4.8),
        (f"M{cx + 30} {cy + 1}C{cx + 60} {cy + 30} {cx + 110} {cy + 70} {cx + 150} {cy + 120}C{cx + 180} {cy + 158} {cx + 230} {cy + 190} {cx + 260} 400", 5, 5.6),
    ]
    for d, w, sp in streams:
        b += f"<path d='{d}' stroke='#ff4a00' stroke-width='{w * 3}' stroke-opacity='.5' fill='none' filter='url(#gw)' stroke-linecap='round'/>"
        b += (f"<path d='{d}' stroke='url(#lv)' stroke-width='{w}' fill='none' stroke-linecap='round'>"
              f"<animate attributeName='stroke-width' values='{w};{w * 1.25:.1f};{w * .9:.1f};{w}' dur='{sp * 1.3:.1f}s' repeatCount='indefinite'/></path>")
        b += (f"<path d='{d}' stroke='#fff1b0' stroke-width='{max(1.6, w * .32):.1f}' stroke-dasharray='26 30' fill='none' stroke-linecap='round' opacity='.9'>"
              f"<animate attributeName='stroke-dashoffset' from='0' to='-112' dur='{sp:.1f}s' repeatCount='indefinite'/></path>")
        b += (f"<path d='{d}' stroke='#ffd27a' stroke-width='{max(1, w * .18):.1f}' stroke-dasharray='8 46' fill='none' stroke-linecap='round' opacity='.8'>"
              f"<animate attributeName='stroke-dashoffset' from='0' to='-108' dur='{sp * .72:.1f}s' repeatCount='indefinite'/></path>")
    # patlamalar: iki ayrı döngü (8 sn ve 13 sn) → düzensiz görünür
    for dur, n, h, seed in ((8, 14, 150, 3), (13, 18, 190, 4)):
        random.seed(seed)
        t0 = .78
        b += (f"<circle cx='{cx}' cy='{cy - 6}' r='70' fill='url(#fl)' opacity='0'>"
              f"<animate attributeName='opacity' values='0;0;1;.4;0' keyTimes='0;{t0};{t0 + .03};{t0 + .1};1' dur='{dur}s' repeatCount='indefinite'/>"
              f"<animate attributeName='r' values='30;30;90;70;30' keyTimes='0;{t0};{t0 + .04};{t0 + .1};1' dur='{dur}s' repeatCount='indefinite'/></circle>")
        for i in range(n):
            dx = random.uniform(-150, 150)
            hh = random.uniform(h * .5, h)
            r = random.uniform(2, 5.5)
            path = f"M0 0Q{dx * .5:.0f} {-hh * 1.6:.0f} {dx:.0f} {random.uniform(10, 60):.0f}"
            b += (f"<g transform='translate({cx} {cy - 4})'><circle r='{r:.1f}' fill='#ffcf6b' opacity='0'>"
                  f"<animateMotion path='{path}' keyPoints='0;0;1;1' keyTimes='0;{t0};.99;1' calcMode='linear' dur='{dur}s' repeatCount='indefinite'/>"
                  f"<animate attributeName='opacity' values='0;0;1;.8;0' keyTimes='0;{t0};{t0 + .02};.96;1' dur='{dur}s' repeatCount='indefinite'/>"
                  f"<animate attributeName='fill' values='#fff3b0;#fff3b0;#ffb020;#ff4a00' keyTimes='0;{t0};.88;1' dur='{dur}s' repeatCount='indefinite'/></circle></g>")
    return doc(b, "0 0 800 400", "xMidYMax slice")


def lava_lake(w=1200, h=200):
    """Geniş lav gölü: parlak magma üzerinde yüzen koyu kabuk plakaları, ışıyan kenarlar."""
    random.seed(17)
    b = ("<defs><linearGradient id='l' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#ffd27a'/><stop offset='.18' stop-color='#ff8a10'/>"
         "<stop offset='.55' stop-color='#d63a00'/><stop offset='1' stop-color='#5a0e00'/></linearGradient>"
         "<radialGradient id='c' cx='.5' cy='.45' r='.55'><stop offset='0' stop-color='#140806'/><stop offset='.75' stop-color='#2a0f08'/><stop offset='1' stop-color='#ff6a00' stop-opacity='0'/></radialGradient>"
         "<filter id='s'><feGaussianBlur stdDeviation='1.6'/></filter><filter id='h' x='-5%' y='-60%' width='110%' height='220%'><feGaussianBlur stdDeviation='10'/></filter></defs>")
    top = smooth(wave_path(-40, w + 40, 26, 8, 4, 33, 30))
    b += f"<path d='{top}V{h}H-40Z' fill='#ff6a00' filter='url(#h)' opacity='.85'/>"
    b += f"<path d='{top}V{h}H-40Z' fill='url(#l)'/>"
    for i in range(50):
        x = random.uniform(0, w)
        y = random.uniform(48, h - 10)
        rx = random.uniform(22, 70) * (.6 + y / h)
        ry = rx * random.uniform(.25, .45)
        b += f"<ellipse cx='{x:.0f}' cy='{y:.0f}' rx='{rx:.0f}' ry='{ry:.0f}' fill='url(#c)' filter='url(#s)' transform='rotate({random.uniform(-8, 8):.0f} {x:.0f} {y:.0f})'/>"
    # bağlantı için kenarda ayna kopya (kesintisiz döngü)
    return doc(b, f"0 0 {w} {h}", "none")
