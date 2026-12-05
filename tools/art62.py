"""v6.2 tema çizimleri: BMW F30 böbrek ızgarası, detaylı Mjolnir, Spider-Man, Kara Kartal, GS motifleri.

Hepsi elle çizilmiş SVG'dir; build_themes.py içe aktarır.
"""
import math
import random


def _q(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


# ------------------------------------------------------------------ BMW F30 böbrek ızgarası
def f30_grille() -> str:
    """F30 3 Serisi: geniş, enine uzun, farlara doğru incelen iki böbrek; krom çerçeve, dikey çıtalar."""
    # sol böbrek (iç kenar x=292); sağ böbrek ayna görüntüsü
    kid = ("M38 70C38 50 50 38 72 36L262 22C280 21 292 32 292 50V150C292 170 280 182 260 182L132 182"
           "C96 182 64 168 48 140C40 124 38 100 38 70Z")
    inner = ("M54 74C54 60 63 52 79 51L258 39C270 38 276 46 276 58V146C276 160 268 166 256 166L136 166"
             "C104 166 78 154 66 132C58 118 54 98 54 74Z")
    defs = ("<defs>"
            "<linearGradient id='ch' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#ffffff'/><stop offset='.28' stop-color='#cfd6df'/>"
            "<stop offset='.5' stop-color='#6d7582'/><stop offset='.62' stop-color='#e9eef4'/><stop offset='1' stop-color='#8c95a2'/></linearGradient>"
            "<linearGradient id='dp' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#05070a'/><stop offset='.5' stop-color='#11151b'/><stop offset='1' stop-color='#030405'/></linearGradient>"
            "<linearGradient id='sl' x1='0' y1='0' x2='1' y2='0'><stop offset='0' stop-color='#2a3039'/><stop offset='.35' stop-color='#d9e0e8'/>"
            "<stop offset='.55' stop-color='#f8fbff'/><stop offset='.8' stop-color='#59616d'/><stop offset='1' stop-color='#1c2027'/></linearGradient>"
            "<linearGradient id='gl' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#fff' stop-opacity='.38'/><stop offset='.4' stop-color='#fff' stop-opacity='0'/></linearGradient>"
            f"<clipPath id='ci'><path d='{inner}'/></clipPath>"
            "<filter id='sh' x='-10%' y='-20%' width='120%' height='150%'><feDropShadow dx='0' dy='8' stdDeviation='8' flood-color='#000' flood-opacity='.7'/></filter>"
            "</defs>")
    slats = ""
    for i in range(14):
        x = 66 + i * 15.2
        slats += f"<rect x='{_q(x)}' y='20' width='6.4' height='170' rx='2' fill='url(#sl)'/>"
        slats += f"<rect x='{_q(x + 6.4)}' y='20' width='3' height='170' fill='#000' fill-opacity='.55'/>"
    one = (f"<g filter='url(#sh)'><path d='{kid}' fill='url(#ch)'/>"
           f"<path d='{kid}' fill='none' stroke='#fff' stroke-opacity='.55' stroke-width='1.4'/>"
           f"<path d='{inner}' fill='url(#dp)'/>"
           f"<g clip-path='url(#ci)'>{slats}<rect x='30' y='20' width='270' height='70' fill='url(#gl)'/>"
           f"<path d='M40 168H300' stroke='#000' stroke-opacity='.6' stroke-width='18'/></g>"
           f"<path d='{inner}' fill='none' stroke='#000' stroke-opacity='.8' stroke-width='3'/>"
           f"<path d='M80 44L258 31' stroke='#fff' stroke-width='2' stroke-opacity='.9' stroke-linecap='round'/></g>")
    body = defs + one + f"<g transform='translate(606 0) scale(-1 1)'>{one}</g>"
    return f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='24 12 558 186'>{body}</svg>"


# ------------------------------------------------------------------ Mjolnir (detaylı 2D)
def mjolnir() -> str:
    """Hafif üç-çeyrek açıdan Mjolnir: eğimli üst yüz, yan yüz, düğüm işlemeli ön yüz, deri sargılı sap, kayış."""
    d = ("<defs>"
         "<linearGradient id='fr' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#e9eef5'/><stop offset='.45' stop-color='#a8b3c3'/><stop offset='.55' stop-color='#7d889a'/><stop offset='1' stop-color='#4d5666'/></linearGradient>"
         "<linearGradient id='tp' x1='0' y1='1' x2='0' y2='0'><stop offset='0' stop-color='#c9d2de'/><stop offset='1' stop-color='#ffffff'/></linearGradient>"
         "<linearGradient id='sd' x1='0' y1='0' x2='1' y2='0'><stop offset='0' stop-color='#5d6779'/><stop offset='1' stop-color='#323946'/></linearGradient>"
         "<linearGradient id='lh' x1='0' y1='0' x2='1' y2='0'><stop offset='0' stop-color='#2c1a10'/><stop offset='.3' stop-color='#7a4b2b'/><stop offset='.55' stop-color='#a8714a'/><stop offset='.8' stop-color='#5a341d'/><stop offset='1' stop-color='#21130b'/></linearGradient>"
         "<linearGradient id='mt' x1='0' y1='0' x2='1' y2='0'><stop offset='0' stop-color='#59616f'/><stop offset='.45' stop-color='#eef2f7'/><stop offset='1' stop-color='#4a515d'/></linearGradient>"
         "<radialGradient id='gw' cx='.5' cy='.5' r='.5'><stop offset='0' stop-color='#bfe3ff' stop-opacity='.9'/><stop offset='1' stop-color='#6fb4ff' stop-opacity='0'/></radialGradient>"
         "<filter id='ds' x='-20%' y='-20%' width='140%' height='140%'><feDropShadow dx='0' dy='6' stdDeviation='6' flood-color='#000' flood-opacity='.55'/></filter>"
         "</defs>")
    # kafa: ön yüz 60..260 x 70..190, üst yüz eğimli, sağ yan yüz
    head = ("<path d='M60 70L84 46H284L260 70Z' fill='url(#tp)'/>"
            "<path d='M260 70L284 46V166L260 190Z' fill='url(#sd)'/>"
            "<rect x='60' y='70' width='200' height='120' rx='4' fill='url(#fr)'/>"
            # pah (bevel) çerçeveleri
            "<rect x='70' y='80' width='180' height='100' rx='3' fill='none' stroke='#fff' stroke-opacity='.55' stroke-width='2'/>"
            "<rect x='74' y='84' width='172' height='92' rx='2' fill='none' stroke='#000' stroke-opacity='.35' stroke-width='2'/>"
            "<path d='M60 70H260' stroke='#fff' stroke-width='2.5'/><path d='M60 190H260' stroke='#2a303b' stroke-width='3'/>"
            "<path d='M84 46H284' stroke='#fff' stroke-width='1.5' stroke-opacity='.9'/>"
            "<path d='M272 58V170' stroke='#000' stroke-opacity='.25' stroke-width='2'/>")
    # ön yüz işlemesi: halka + üçlü düğüm (triquetra) + köşe çizgileri
    cx, cy = 160, 130
    knot = f"<circle cx='{cx}' cy='{cy}' r='40' fill='none' stroke='#3d4554' stroke-width='5'/>"
    knot += f"<circle cx='{cx}' cy='{cy}' r='40' fill='none' stroke='#eef3f9' stroke-width='1.6' stroke-opacity='.8' transform='translate(0 -1.5)'/>"
    for k in range(3):
        a = math.radians(90 + k * 120)
        a2 = math.radians(90 + (k + 1) * 120)
        p1 = (cx + 30 * math.cos(a), cy - 30 * math.sin(a))
        p2 = (cx + 30 * math.cos(a2), cy - 30 * math.sin(a2))
        knot += (f"<path d='M{_q(p1[0])} {_q(p1[1])}A30 30 0 0 1 {_q(p2[0])} {_q(p2[1])}' transform='rotate(0)' fill='none' stroke='#3d4554' stroke-width='5' stroke-linecap='round'/>")
    for k in range(3):
        a = math.radians(-90 + k * 120)
        ox, oy = cx + 15 * math.cos(a), cy + 15 * math.sin(a)
        knot += f"<circle cx='{_q(ox)}' cy='{_q(oy)}' r='17' fill='none' stroke='#3d4554' stroke-width='4.5'/>"
        knot += f"<circle cx='{_q(ox)}' cy='{_q(oy - 1.2)}' r='17' fill='none' stroke='#f2f6fb' stroke-width='1.2' stroke-opacity='.7'/>"
    knot += f"<circle cx='{cx}' cy='{cy}' r='5' fill='#3d4554'/>"
    corner = ""
    for (x, y, sx, sy) in ((78, 88, 1, 1), (242, 88, -1, 1), (78, 172, 1, -1), (242, 172, -1, -1)):
        corner += f"<path d='M{x} {y + sy * 22}V{y}H{x + sx * 22}' fill='none' stroke='#3d4554' stroke-width='3'/>"
        corner += f"<path d='M{x + sx * 6} {y + sy * 16}V{y + sy * 6}H{x + sx * 16}' fill='none' stroke='#3d4554' stroke-width='2' stroke-opacity='.7'/>"
    # üst yüzdeki rün çizgisi
    runes = "<path d='M104 58L112 52M120 58L124 52L128 58M140 52V58L146 55M158 58L162 52L166 58M180 52L186 58M186 52L180 58M200 58V52L206 55L200 58M222 52L226 58L230 52M246 58L252 52' stroke='#55606f' stroke-width='1.6' stroke-linecap='round' fill='none'/>"
    # sap: boyun halkası + deri sargı + metal topuz + kayış
    neck = ("<path d='M140 190H180L176 206H144Z' fill='url(#mt)'/>"
            "<rect x='138' y='204' width='44' height='12' rx='3' fill='url(#mt)'/>"
            "<path d='M140 210H180' stroke='#2b3039' stroke-width='1.4'/>")
    shaft = "<rect x='145' y='216' width='30' height='150' fill='url(#lh)'/>"
    wraps = ""
    for i in range(12):
        y = 218 + i * 12.4
        wraps += f"<path d='M145 {_q(y + 9)}L175 {_q(y)}L175 {_q(y + 5)}L145 {_q(y + 14)}Z' fill='#1a0f08' fill-opacity='.55'/>"
        wraps += f"<path d='M145 {_q(y + 8)}L175 {_q(y - 1)}' stroke='#d79a6b' stroke-opacity='.5' stroke-width='1'/>"
    pommel = ("<path d='M140 366H180L186 376L180 390H140L134 376Z' fill='url(#mt)'/>"
              "<path d='M134 376H186' stroke='#2b3039' stroke-width='1.4'/>"
              "<circle cx='160' cy='378' r='4.5' fill='#39404c'/>")
    strap = ("<path d='M160 390C150 402 142 420 150 432C158 442 172 438 174 424C176 412 168 400 160 390Z' fill='none' stroke='#3a2414' stroke-width='6' stroke-linejoin='round'/>"
             "<path d='M160 390C150 402 142 420 150 432C158 442 172 438 174 424C176 412 168 400 160 390Z' fill='none' stroke='#9a6440' stroke-width='2'/>")
    glow = "<ellipse cx='172' cy='118' rx='150' ry='120' fill='url(#gw)' opacity='.35'/>"
    body = d + glow + f"<g filter='url(#ds)'>{strap}{shaft}{wraps}{neck}{pommel}{head}{knot}{corner}{runes}</g>"
    return f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='30 20 290 430'>{body}</svg>"


# ------------------------------------------------------------------ Spider-Man
def spider_chest(c="#0a0a0d") -> str:
    """Kostüm göğsündeki örümcek: keskin bacaklar, boğumlu gövde."""
    body = (f"<ellipse cx='50' cy='37' rx='6.2' ry='8.5' fill='{c}'/><ellipse cx='50' cy='26.5' rx='4' ry='4.4' fill='{c}'/>"
            f"<path d='M50 44C56 44 59 52 58 62C57 72 53 80 50 84C47 80 43 72 42 62C41 52 44 44 50 44Z' fill='{c}'/>")
    legs = ""
    L = [((45, 31), (33, 22), (30, 6)), ((44, 35), (28, 30), (14, 16)), ((44, 40), (27, 46), (14, 62)), ((45, 44), (34, 58), (32, 82))]
    for s in (1, -1):
        for (a, b, e) in L:
            pts = [(50 + s * (x - 50), y) for x, y in (a, b, e)]
            legs += (f"<path d='M{_q(pts[0][0])} {pts[0][1]}L{_q(pts[1][0])} {pts[1][1]}L{_q(pts[2][0])} {pts[2][1]}' fill='none' stroke='{c}' "
                     f"stroke-width='3.4' stroke-linejoin='miter' stroke-linecap='round'/>")
    return legs + body


def spider_mask() -> str:
    """Analog başlığı: kırmızı maske, ağ çizgileri, beyaz lensli göz kalıbı."""
    web = ""
    for k in range(16):
        a = math.radians(k * 22.5)
        web += f"<path d='M50 58L{_q(50 + 70 * math.cos(a))} {_q(58 + 70 * math.sin(a))}' stroke='#14050a' stroke-width='1.3' stroke-opacity='.8'/>"
    for r in (10, 19, 29, 40, 52):
        pts = []
        for k in range(17):
            a = math.radians(k * 22.5)
            rr = r - (2.2 if k % 2 else 0)
            pts.append((50 + rr * math.cos(a), 58 + rr * math.sin(a)))
        dd = "M" + "L".join(f"{_q(x)} {_q(y)}" for x, y in pts)
        web += f"<path d='{dd}' fill='none' stroke='#14050a' stroke-width='1.2' stroke-opacity='.75'/>"
    eye = ("M8 40C16 28 32 26 44 40C46 46 42 54 34 56C22 58 12 52 8 40Z")
    eyes = (f"<path d='{eye}' fill='#0b0b0e'/><path d='M14 41C20 33 31 32 39.5 41.5C40.5 46 38 50 32.5 51C24 52 17 48 14 41Z' fill='#f6f8fb'/>"
            f"<g transform='translate(100 0) scale(-1 1)'><path d='{eye}' fill='#0b0b0e'/><path d='M14 41C20 33 31 32 39.5 41.5C40.5 46 38 50 32.5 51C24 52 17 48 14 41Z' fill='#f6f8fb'/></g>"
            "<path d='M16 38C22 33 30 33 36 37' stroke='#fff' stroke-opacity='.9' stroke-width='1.4' fill='none'/>"
            "<path d='M84 38C78 33 70 33 64 37' stroke='#fff' stroke-opacity='.9' stroke-width='1.4' fill='none'/>")
    return (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><defs><radialGradient id='m' cx='.42' cy='.3' r='.75'>"
            "<stop offset='0' stop-color='#ff4a5e'/><stop offset='.55' stop-color='#c8102e'/><stop offset='1' stop-color='#5a0612'/></radialGradient>"
            "<clipPath id='c'><circle cx='50' cy='50' r='50'/></clipPath></defs>"
            f"<g clip-path='url(#c)'><rect width='100' height='100' fill='url(#m)'/>{web}{eyes}</g></svg>")


def spider_city(tile_w=900, h=260, seed=7) -> str:
    """Gece New York silueti: çatılar, su kuleleri, yanan pencereler; alt kenarda kırmızı şehir ışığı."""
    random.seed(seed)
    b = ""
    x = 0
    while x < tile_w:
        w = random.randint(40, 95)
        bh = random.randint(70, 210)
        top = h - bh
        b += f"<rect x='{x}' y='{top}' width='{w}' height='{bh}' fill='#06070d'/>"
        if random.random() < .25:
            b += f"<path d='M{x + w / 2 - 6} {top}L{x + w / 2} {top - 30}L{x + w / 2 + 6} {top}Z' fill='#06070d'/>"
        if random.random() < .3:
            wx = x + random.randint(8, max(9, w - 20))
            b += f"<rect x='{wx}' y='{top - 16}' width='12' height='12' fill='#06070d'/><path d='M{wx - 1} {top - 16}L{wx + 6} {top - 22}L{wx + 13} {top - 16}Z' fill='#06070d'/>"
        for yy in range(top + 8, h - 6, 11):
            for xx in range(x + 6, x + w - 6, 9):
                if random.random() < .22:
                    col = random.choice(("#ffd98a", "#ffe9b8", "#9fc8ff", "#ff9a8a"))
                    b += f"<rect x='{xx}' y='{yy}' width='3.2' height='4.4' fill='{col}' fill-opacity='{random.uniform(.35, .9):.2f}'/>"
        x += w + random.randint(0, 6)
    return f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {tile_w} {h}' preserveAspectRatio='none'>{b}</svg>"


def spider_swing() -> str:
    """Ağla sallanan siluet (geniş katman, soldan sağa uçar)."""
    fig = ("<g transform='translate(300 210) rotate(-18)'>"
           "<ellipse cx='0' cy='0' rx='9' ry='15' fill='#08080c'/><circle cx='2' cy='-20' r='7' fill='#08080c'/>"
           "<path d='M-4 -8L-26 -34L-28 -52' stroke='#08080c' stroke-width='5.5' stroke-linecap='round' fill='none'/>"
           "<path d='M6 -6L24 2L34 -8' stroke='#08080c' stroke-width='5' stroke-linecap='round' fill='none'/>"
           "<path d='M-4 12L-18 30L-10 46' stroke='#08080c' stroke-width='6' stroke-linecap='round' fill='none'/>"
           "<path d='M4 12L20 24L34 22' stroke='#08080c' stroke-width='6' stroke-linecap='round' fill='none'/></g>")
    line = "<path d='M272 160L120 0' stroke='#e9eef7' stroke-opacity='.75' stroke-width='1.6'/>"
    return f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 400 300'>{line}{fig}</svg>"


# ------------------------------------------------------------------ Beşiktaş: Kara Kartal
def bjk_eagle(c="#ffffff") -> str:
    """Kanatları yukarı açık heraldik kartal: ayrık uçuş tüyleri, keskin gaga, pençeler."""
    def feather(bx, by, ang, ln, wd):
        a = math.radians(ang)
        ux, uy = math.cos(a), math.sin(a)
        nx, ny = -uy, ux
        tip = (bx + ux * ln, by + uy * ln)
        p = [(bx + nx * wd, by + ny * wd), (tip[0] + nx * wd * .35, tip[1] + ny * wd * .35), tip, (bx - nx * wd * .2, by - ny * wd * .2)]
        return "M" + "L".join(f"{_q(x)} {_q(y)}" for x, y in p) + "Z"
    w = ""
    S, Wr = (90, 92), (40, 52)
    # örtü tüyleri (kol üstü dolgu)
    w += f"<path d='M96 104C80 96 60 84 44 66L38 50C52 58 72 70 92 80Z' fill='{c}'/>"
    for i in range(6):                         # birincil tüyler: bilekten yukarı-dışa
        t = i / 5
        bx, by = Wr[0] + 10 * t, Wr[1] + 10 * t
        w += f"<path d='{feather(bx, by, -112 - 22 * t * -1 - 40 * t, 54 - 6 * i, 4.6)}' fill='{c}'/>"
    for i in range(7):                         # ikincil tüyler: kol boyunca aşağı-dışa
        t = i / 6
        bx, by = Wr[0] + (S[0] - Wr[0]) * t, Wr[1] + (S[1] - Wr[1]) * t
        w += f"<path d='{feather(bx, by, 150 - 18 * t, 30 - 10 * t, 4.4)}' fill='{c}'/>"
    body = (f"<path d='M100 72C110 72 116 82 116 96C116 118 110 134 100 150C90 134 84 118 84 96C84 82 90 72 100 72Z' fill='{c}'/>"
            f"<path d='M100 44C109 44 115 50 115 59C115 66 111 71 105 73L100 76C94 73 88 68 88 60C88 51 93 44 100 44Z' fill='{c}'/>"
            f"<path d='M113 53L130 58L122 61L113 64Z' fill='{c}'/><path d='M122 61L126 66L116 63Z' fill='{c}'/>"
            "<path d='M104 54L112 55' stroke='#000' stroke-width='2.2' stroke-linecap='round'/>"
            f"<path d='M90 148L80 166L94 158L100 172L106 158L120 166L110 148Z' fill='{c}'/>"
            f"<path d='M92 128L84 138L88 140L94 132ZM108 128L116 138L112 140L106 132Z' fill='{c}'/>")
    return (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='-4 -10 208 186'>{w}"
            f"<g transform='translate(200 0) scale(-1 1)'>{w}</g>{body}</svg>")


# ------------------------------------------------------------------ Galatasaray: tribün meşaleleri / duman
def gs_flare() -> str:
    """Tribün meşalesi: sıcak çekirdek, yükselen kırmızı duman bulutları (tek parça, alttan yükselen katman)."""
    random.seed(19)
    b = "<defs><radialGradient id='s' cx='.5' cy='.5' r='.5'><stop offset='0' stop-color='#ff3b2f' stop-opacity='.55'/><stop offset='1' stop-color='#c8102e' stop-opacity='0'/></radialGradient>"
    b += "<radialGradient id='f' cx='.5' cy='.5' r='.5'><stop offset='0' stop-color='#fff6d0'/><stop offset='.35' stop-color='#ffb020'/><stop offset='1' stop-color='#ff4010' stop-opacity='0'/></radialGradient></defs>"
    for _ in range(26):
        b += f"<circle cx='{random.uniform(20, 380):.0f}' cy='{random.uniform(20, 520):.0f}' r='{random.uniform(30, 80):.0f}' fill='url(#s)' opacity='{random.uniform(.35, .8):.2f}'/>"
    return f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 400 560'>{b}</svg>"


def gs_glow_core() -> str:
    return ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><defs><radialGradient id='f' cx='.5' cy='.5' r='.5'>"
            "<stop offset='0' stop-color='#fff6d0'/><stop offset='.3' stop-color='#ffc63a'/><stop offset='.6' stop-color='#ff5a1a' stop-opacity='.6'/>"
            "<stop offset='1' stop-color='#ff2a10' stop-opacity='0'/></radialGradient></defs><circle cx='50' cy='50' r='50' fill='url(#f)'/></svg>")
