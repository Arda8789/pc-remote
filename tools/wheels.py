"""TactPad direksiyon çizimleri (v7.2).

Her marka için gerçek direksiyonun karakterini taşıyan, katmanlı ve dokulu SVG çizimleri:
kenar şekli (yuvarlak / düz alt / D), malzeme (deri, delikli deri, karbon, alcantara, krom), dikiş, tepe işareti,
kollar ve tuş grupları, vites kulakçıkları, LED vites ışıkları.

Ortak kural: göbek merkezi tam (0,0) noktasındadır; logo CSS ile bu merkeze yerleştirilir.
viewBox: -125 -125 250 250  (direksiyon yaklaşık 220 çapında).
"""
import math


def q(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def smin(a, b, k):
    """Yumuşak minimum: düz kenarların köşelerini yuvarlatır."""
    return -k * math.log(math.exp(-a / k) + math.exp(-b / k))


def contour(r, flat_bottom=None, flat_top=None, k=7, n=240, squash=1.0):
    """Daire (isteğe bağlı düz alt/üst kenar, yumuşak köşe) noktaları."""
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = r * math.cos(t) * squash, r * math.sin(t)
        if flat_bottom is not None and y > 0:
            y = smin(y, flat_bottom, k)
        if flat_top is not None and y < 0:
            y = -smin(-y, flat_top, k)
        pts.append((x, y))
    return pts


def path(pts, close=True):
    d = "M" + "L".join(f"{q(x)} {q(y)}" for x, y in pts)
    return d + ("Z" if close else "")


class Wheel:
    def __init__(self, R=106, w=15, fb=None, ft=None, k=8, squash=1.0):
        self.R, self.w, self.fb, self.ft, self.k, self.sq = R, w, fb, ft, k, squash
        self.outer = contour(R, fb, ft, k, squash=squash)
        self.inner = contour(R - w, None if fb is None else fb - w, None if ft is None else ft - w, max(3, k - 3), squash=(R * squash - w) / (R - w) if squash != 1 else 1)
        self.rim = path(self.outer) + path(list(reversed(self.inner)))
        self.mid = contour(R - w / 2, None if fb is None else fb - w / 2, None if ft is None else ft - w / 2, k, squash=(R * squash - w / 2) / (R - w / 2) if squash != 1 else 1)

    def stitch(self, off, col, dash="2.6 2", width=.9, seg=None):
        """Kenar dikişi (off: dış kenardan içe uzaklık)."""
        r = self.R - off
        fb = None if self.fb is None else self.fb - off
        ft = None if self.ft is None else self.ft - off
        pts = contour(r, fb, ft, self.k, squash=(self.R * self.sq - off) / r if self.sq != 1 else 1)
        if seg:
            a0, a1 = seg
            n = len(pts)
            pts = [pts[int(i) % n] for i in range(int(a0 / 360 * n), int(a1 / 360 * n))]
            return f"<path d='{path(pts, False)}' fill='none' stroke='{col}' stroke-width='{width}' stroke-dasharray='{dash}' stroke-linecap='round'/>"
        return f"<path d='{path(pts)}' fill='none' stroke='{col}' stroke-width='{width}' stroke-dasharray='{dash}' stroke-linecap='round'/>"


# ------------------------------------------------------------------ ortak tanımlar (desenler, gradyanlar, filtreler)
DEFS = """
<linearGradient id='chr' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#fdfdfd'/><stop offset='.35' stop-color='#b9bec7'/><stop offset='.5' stop-color='#6d727c'/><stop offset='.62' stop-color='#e8ebef'/><stop offset='1' stop-color='#8a8f99'/></linearGradient>
<linearGradient id='chrh' x1='0' y1='0' x2='1' y2='0'><stop offset='0' stop-color='#8a8f99'/><stop offset='.45' stop-color='#f6f7f9'/><stop offset='.6' stop-color='#a9aeb6'/><stop offset='1' stop-color='#6d727c'/></linearGradient>
<linearGradient id='gbl' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#3a3d44'/><stop offset='.5' stop-color='#15161a'/><stop offset='1' stop-color='#050506'/></linearGradient>
<linearGradient id='pbl' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#2c2e34'/><stop offset='1' stop-color='#0b0c0e'/></linearGradient>
<radialGradient id='hubL' cx='.42' cy='.32' r='.8'><stop offset='0' stop-color='#3b3d43'/><stop offset='.6' stop-color='#1a1b1f'/><stop offset='1' stop-color='#09090b'/></radialGradient>
<radialGradient id='rimL' cx='.5' cy='.18' r='.95'><stop offset='0' stop-color='#4a4c53'/><stop offset='.45' stop-color='#1c1d21'/><stop offset='1' stop-color='#08080a'/></radialGradient>
<pattern id='carb' width='6' height='6' patternUnits='userSpaceOnUse' patternTransform='rotate(45)'>
  <rect width='6' height='6' fill='#111215'/><rect width='3' height='3' fill='#24262b'/><rect x='3' y='3' width='3' height='3' fill='#24262b'/>
  <rect width='3' height='1' fill='#34373d'/><rect x='3' y='3' width='3' height='1' fill='#34373d'/></pattern>
<pattern id='perf' width='3.2' height='3.2' patternUnits='userSpaceOnUse'><circle cx='1.6' cy='1.6' r='.55' fill='#000' fill-opacity='.65'/></pattern>
<pattern id='perfL' width='3.2' height='3.2' patternUnits='userSpaceOnUse'><circle cx='1.6' cy='1.6' r='.5' fill='#6b5a44' fill-opacity='.45'/></pattern>
<filter id='alc' x='0' y='0' width='100%' height='100%'><feTurbulence type='fractalNoise' baseFrequency='1.6' numOctaves='2' seed='3' result='n'/>
  <feColorMatrix in='n' values='0 0 0 0 .1  0 0 0 0 .1  0 0 0 0 .11  0 0 0 .55 0' result='c'/><feComposite in='c' in2='SourceGraphic' operator='in'/></filter>
<filter id='sh' x='-20%' y='-20%' width='140%' height='140%'><feDropShadow dx='0' dy='5' stdDeviation='5' flood-color='#000' flood-opacity='.55'/></filter>
<filter id='glow' x='-80%' y='-80%' width='260%' height='260%'><feGaussianBlur stdDeviation='1.6' result='b'/><feMerge><feMergeNode in='b'/><feMergeNode in='b'/><feMergeNode in='SourceGraphic'/></feMerge></filter>
<linearGradient id='gloss' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#fff' stop-opacity='.22'/><stop offset='.35' stop-color='#fff' stop-opacity='0'/></linearGradient>
"""


def svg(body, extra_defs=""):
    return (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='-125 -125 250 250'><defs>{DEFS}{extra_defs}</defs>"
            f"<g filter='url(#sh)'>{body}</g></svg>")


# ------------------------------------------------------------------ parçalar
def rim_layers(W, base, top_mat=None, bot_mat=None, top_cut=-58, bot_cut=58, grip=True, gloss=True, perf=False, perf_ids=None, sides_alc=False):
    """Kenar: taban malzeme, isteğe bağlı karbon üst/alt bölümler, delikli yan tutamaklar."""
    cid = f"rc{abs(hash((W.R, W.fb, W.ft, top_cut, bot_cut))) % 100000}"
    out = f"<clipPath id='{cid}'><path d='{W.rim}' fill-rule='evenodd'/></clipPath>"
    out += f"<path d='{W.rim}' fill-rule='evenodd' fill='{base}'/>"
    if sides_alc:
        out += f"<path d='{W.rim}' fill-rule='evenodd' fill='#2a2b2f' filter='url(#alc)'/>"
    if perf:
        pid = perf_ids or 'perf'
        out += f"<g clip-path='url(#{cid})'><rect x='-130' y='{top_cut}' width='260' height='{bot_cut - top_cut}' fill='url(#{pid})'/></g>"
    if top_mat:
        out += f"<g clip-path='url(#{cid})'><rect x='-130' y='-130' width='260' height='{130 + top_cut}' fill='{top_mat}'/></g>"
        out += f"<g clip-path='url(#{cid})'><path d='M-130 {top_cut}H130' stroke='#000' stroke-opacity='.6' stroke-width='1.4'/></g>"
    if bot_mat:
        out += f"<g clip-path='url(#{cid})'><rect x='-130' y='{bot_cut}' width='260' height='{130 - bot_cut}' fill='{bot_mat}'/></g>"
        out += f"<g clip-path='url(#{cid})'><path d='M-130 {bot_cut}H130' stroke='#000' stroke-opacity='.6' stroke-width='1.4'/></g>"
    if gloss:
        out += f"<path d='{W.rim}' fill-rule='evenodd' fill='url(#gloss)'/>"
        # parmak tutamağı gölgeleri (saat 9-10 ve 2-3 yönü)
    if grip:
        out += (f"<g clip-path='url(#{cid})' fill='none' stroke='#000' stroke-opacity='.35' stroke-width='3'>"
                f"<path d='M{-W.R + 2} -18Q{-W.R + W.w / 2} 0 {-W.R + 2} 18'/><path d='M{W.R - 2} -18Q{W.R - W.w / 2} 0 {W.R - 2} 18'/></g>")
    out += f"<path d='{path(W.outer)}' fill='none' stroke='#000' stroke-opacity='.7' stroke-width='1'/>"
    out += f"<path d='{path(W.inner)}' fill='none' stroke='#fff' stroke-opacity='.08' stroke-width='1'/>"
    return out


def marker(W, col, width=9):
    cid = f"mk{abs(hash((W.R, W.fb, W.ft, col))) % 100000}"
    y0 = -(W.ft if W.ft is not None else W.R) - 2
    return (f"<clipPath id='{cid}'><path d='{W.rim}' fill-rule='evenodd'/></clipPath>"
            f"<g clip-path='url(#{cid})'><rect x='{-width / 2}' y='{y0}' width='{width}' height='{W.w + 4}' fill='{col}'/>"
            f"<rect x='{-width / 2}' y='{y0}' width='{width}' height='{W.w + 4}' fill='url(#gloss)'/></g>")


def btn(x, y, w=11, h=8, icon="", fill='url(#pbl)', r=2.2, col='#e9edf3'):
    ic = {
        '+': f"<path d='M{x - 2} {y}h4M{x} {y - 2}v4' stroke='{col}' stroke-width='.9' stroke-linecap='round'/>",
        '-': f"<path d='M{x - 2} {y}h4' stroke='{col}' stroke-width='.9' stroke-linecap='round'/>",
        'ok': f"<circle cx='{x}' cy='{y}' r='1.6' fill='none' stroke='{col}' stroke-width='.8'/>",
        'up': f"<path d='M{x - 2} {y + 1}l2-2 2 2' fill='none' stroke='{col}' stroke-width='.9' stroke-linecap='round'/>",
        'dn': f"<path d='M{x - 2} {y - 1}l2 2 2-2' fill='none' stroke='{col}' stroke-width='.9' stroke-linecap='round'/>",
        'l': f"<path d='M{x + 1} {y - 2}l-2 2 2 2' fill='none' stroke='{col}' stroke-width='.9' stroke-linecap='round'/>",
        'r': f"<path d='M{x - 1} {y - 2}l2 2-2 2' fill='none' stroke='{col}' stroke-width='.9' stroke-linecap='round'/>",
        'tel': f"<path d='M{x - 2} {y - 1.4}q.6 2.8 4 3.2' fill='none' stroke='{col}' stroke-width='.9' stroke-linecap='round'/>",
        'mic': f"<path d='M{x} {y - 2}v2.4M{x - 1.6} {y}a1.6 1.6 0 0 0 3.2 0M{x} {y + 1.6}v.8' fill='none' stroke='{col}' stroke-width='.8' stroke-linecap='round'/>",
        'menu': f"<path d='M{x - 2} {y - 1.2}h4M{x - 2} {y}h4M{x - 2} {y + 1.2}h4' stroke='{col}' stroke-width='.7'/>",
        'vol': f"<path d='M{x - 2} {y - .8}h1l1.4-1.2v4l-1.4-1.2h-1z' fill='{col}'/>",
        'cc': f"<path d='M{x - 2.2} {y + 1}a2.4 2.4 0 1 1 4.4 0' fill='none' stroke='{col}' stroke-width='.8'/><path d='M{x} {y + .6}l1.2-1.6' stroke='{col}' stroke-width='.7'/>",
        'm1': f"<text x='{x}' y='{y + 1.4}' font-family='Arial' font-weight='700' font-size='4.2' fill='{col}' text-anchor='middle'>M1</text>",
        'm2': f"<text x='{x}' y='{y + 1.4}' font-family='Arial' font-weight='700' font-size='4.2' fill='{col}' text-anchor='middle'>M2</text>",
    }.get(icon, "")
    return (f"<rect x='{x - w / 2}' y='{y - h / 2}' width='{w}' height='{h}' rx='{r}' fill='{fill}' stroke='#000' stroke-opacity='.6' stroke-width='.5'/>"
            f"<rect x='{x - w / 2 + .5}' y='{y - h / 2 + .4}' width='{w - 1}' height='{h / 2.2}' rx='{r - .6}' fill='#fff' fill-opacity='.07'/>{ic}")


def paddle(side, col='url(#chrh)', y=-36, h=46, w=12, angle=8, stroke='#000', dx=0):
    """Vites kulakçığı: simitin ARKASINDA, iç kısmı simitle örtülü, dış ucu dışarı taşar."""
    s = 1 if side > 0 else -1
    x = s * (101 + dx)
    r = min(w / 2, 5)
    return (f"<g transform='rotate({s * angle} {x} {y + h / 2})'>"
            f"<rect x='{x - w / 2}' y='{y}' width='{w}' height='{h}' rx='{r}' fill='{col}' stroke='{stroke}' stroke-opacity='.65' stroke-width='.8'/>"
            f"<rect x='{x - w / 2 + 1}' y='{y + 1}' width='{w - 2}' height='{h * .35}' rx='{r - .5}' fill='#fff' fill-opacity='.18'/></g>")


def top_mid_y(W, x):
    """Simitin üst yarısında, orta çizgi üzerindeki y (LED'ler simitin üstüne oturur)."""
    best = min((p for p in W.mid if p[1] < 0), key=lambda p: abs(p[0] - x))
    return best[1]


def shift_leds(W, colors, y_off=3, n=None):
    """Üst kenardaki LED vites ışıkları."""
    n = n or len(colors)
    r = (W.ft if W.ft is not None else W.R) - W.w / 2 - y_off
    out = "<g filter='url(#glow)'>"
    for i, c in enumerate(colors):
        a = math.radians(-90 + (i - (n - 1) / 2) * 6.2)
        x, y = (W.R - W.w / 2) * math.cos(a), -r if W.ft is not None else (W.R - W.w / 2) * math.sin(a)
        out += f"<rect x='{q(x - 1.6)}' y='{q(y - 1.2)}' width='3.2' height='2.4' rx='.8' fill='{c}'/>"
    return out + "</g>"


def hub(shape, fill='url(#hubL)', stroke='#000'):
    return f"<path d='{shape}' fill='{fill}' stroke='{stroke}' stroke-opacity='.7' stroke-width='1'/><path d='{shape}' fill='url(#gloss)'/>"


def rounded_rect(x, y, w, h, r):
    return f"M{x + r} {y}H{x + w - r}Q{x + w} {y} {x + w} {y + r}V{y + h - r}Q{x + w} {y + h} {x + w - r} {y + h}H{x + r}Q{x} {y + h} {x} {y + h - r}V{y + r}Q{x} {y} {x + r} {y}Z"


def circle_path(r):
    return f"M{-r} 0A{r} {r} 0 1 0 {r} 0A{r} {r} 0 1 0 {-r} 0Z"


# ------------------------------------------------------------------ 3 kollu spor gövde (çoğu marka için temel)
def sport_spokes(fill='url(#gbl)', trim='url(#chr)', y=-4, bottom='V', bw=26, bottom_fill=None, wide=1.0):
    """Yatay iki kol + alt kol; krom çerçeveli tuş panelleri için alan bırakır."""
    s = ""
    for sx in (-1, 1):
        s += (f"<path d='M{sx * 28} {y - 14}C{sx * 50} {y - 17} {sx * 76} {y - 14} {sx * 94} {y - 8}L{sx * 95} {y + 12}"
              f"C{sx * 80} {y + 18} {sx * 56} {y + 22} {sx * 32} {y + 24}Z' fill='{fill}' stroke='#000' stroke-opacity='.6' stroke-width='.8'/>")
        s += f"<path d='M{sx * 34} {y + 22}C{sx * 56} {y + 20} {sx * 80} {y + 16} {sx * 94} {y + 11}' fill='none' stroke='{trim}' stroke-width='1.6'/>"
    bf = bottom_fill or fill
    if bottom == 'V':
        s += (f"<path d='M-{bw / 2} 30L-{bw / 2 + 4} 62Q-{bw / 2 + 4} 92 -10 98H10Q{bw / 2 + 4} 92 {bw / 2 + 4} 62L{bw / 2} 30Z' fill='{bf}' stroke='#000' stroke-opacity='.6' stroke-width='.8'/>")
    elif bottom == 'Y':
        s += (f"<path d='M-14 30C-22 52 -30 74 -26 98H-12C-12 78 -6 58 0 46C6 58 12 78 12 98H26C30 74 22 52 14 30Z' fill='{bf}' stroke='#000' stroke-opacity='.6' stroke-width='.8'/>")
    elif bottom == 'bar':
        s += f"<path d='M-11 30H11L13 98H-13Z' fill='{bf}' stroke='#000' stroke-opacity='.6' stroke-width='.8'/>"
    return s


# ================================================================== MARKA DİREKSİYONLARI
def wheel_default():
    """Varsayılan: ince, hafif, düz alt spor direksiyon (tema renklerinden bağımsız nötr)."""
    W = Wheel(R=106, w=13, fb=92, k=9)
    bk = ''
    b = rim_layers(W, 'url(#rimL)', perf=True, top_cut=-50, bot_cut=60)
    b += W.stitch(1.8, '#8a8f99') + W.stitch(W.w - 1.8, '#8a8f99')
    b += marker(W, '#c9ced6', 7)
    b += sport_spokes(bottom='V', bw=22)
    b += hub(rounded_rect(-36, -30, 72, 62, 22))
    b += btn(-58, -4, 12, 8, 'up') + btn(-72, -2, 9, 8, 'menu') + btn(58, -4, 12, 8, '+') + btn(72, -2, 9, 8, '-')
    return svg(bk + b)


def wheel_gti():
    """VW Golf GTI (Mk7.5): düz alt, karbon üst/alt, delikli deri yanlar, kırmızı dikiş ve tepe şeridi, GTI rozeti."""
    W = Wheel(R=106, w=15, fb=90, k=10)
    bk = ''
    b = rim_layers(W, 'url(#rimL)', top_mat='url(#carb)', bot_mat='url(#carb)', perf=True, top_cut=-62, bot_cut=56)
    b += W.stitch(2, '#e3262f', '2.4 1.8', 1) + W.stitch(W.w - 2, '#e3262f', '2.4 1.8', 1)
    b += marker(W, '#e3262f', 9)
    bk += paddle(-1, 'url(#chrh)', -52, 40, 11, 14) + paddle(1, 'url(#chrh)', -52, 40, 11, 14)
    b += sport_spokes(fill='url(#gbl)', trim='url(#chr)', bottom='V', bw=24, bottom_fill='url(#chr)')
    b += "<path d='M-10 74H10L8 86H-8Z' fill='#111'/><text x='0' y='83.6' font-family='Arial Black,Arial' font-weight='900' font-style='italic' font-size='9.5' fill='#e3262f' text-anchor='middle'>GTI</text>"
    b += hub(rounded_rect(-34, -32, 68, 64, 24))
    for sx in (-1, 1):
        x0 = sx * 60
        b += f"<rect x='{x0 - 16}' y='-15' width='32' height='22' rx='5' fill='#0d0e10' stroke='url(#chr)' stroke-width='1.2'/>"
    b += btn(-68, -9, 11, 8, 'l') + btn(-52, -9, 11, 8, 'r') + btn(-68, 1, 11, 8, 'ok') + btn(-52, 1, 11, 8, 'menu')
    b += btn(52, -9, 11, 8, 'vol') + btn(68, -9, 11, 8, 'tel') + btn(52, 1, 11, 8, '+') + btn(68, 1, 11, 8, '-')
    return svg(bk + b)


def wheel_rline():
    """VW R-Line: düz alt, tamamı delikli siyah deri, gri dikiş, parlak siyah + krom kollar, R rozeti."""
    W = Wheel(R=106, w=15, fb=90, k=10)
    bk = ''
    b = rim_layers(W, 'url(#rimL)', perf=True, top_cut=-120, bot_cut=120)
    b += W.stitch(2, '#9aa3b1', '2.4 1.8', .9) + W.stitch(W.w - 2, '#9aa3b1', '2.4 1.8', .9)
    b += sport_spokes(fill='url(#gbl)', trim='url(#chr)', bottom='V', bw=24, bottom_fill='url(#gbl)')
    b += "<path d='M-9 76H9L7 88H-7Z' fill='url(#chr)'/><text x='0' y='86' font-family='Arial Black,Arial' font-weight='900' font-style='italic' font-size='10' fill='#0b0c0e' text-anchor='middle'>R</text>"
    b += "<path d='M-14 70H14' stroke='#0aa0ff' stroke-width='1.4' stroke-linecap='round' opacity='.85'/>"
    b += hub(rounded_rect(-34, -32, 68, 64, 24))
    for sx in (-1, 1):
        b += f"<rect x='{sx * 60 - 16}' y='-15' width='32' height='22' rx='5' fill='#0d0e10' stroke='url(#chr)' stroke-width='1.2'/>"
    b += btn(-68, -9, 11, 8, 'l') + btn(-52, -9, 11, 8, 'r') + btn(-68, 1, 11, 8, 'ok') + btn(-52, 1, 11, 8, 'menu')
    b += btn(52, -9, 11, 8, 'vol') + btn(68, -9, 11, 8, 'tel') + btn(52, 1, 11, 8, '+') + btn(68, 1, 11, 8, '-')
    return svg(bk + b)


MAYBACH_DEFS = """
<radialGradient id='beige' cx='.5' cy='.2' r='.95'><stop offset='0' stop-color='#efe4d2'/><stop offset='.5' stop-color='#d6c6ab'/><stop offset='1' stop-color='#a8977c'/></radialGradient>
<radialGradient id='beigeH' cx='.45' cy='.3' r='.85'><stop offset='0' stop-color='#f3ead9'/><stop offset='.6' stop-color='#d9cab0'/><stop offset='1' stop-color='#b5a487'/></radialGradient>
<linearGradient id='glass' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#3a3b40'/><stop offset='.5' stop-color='#0c0c0e'/><stop offset='1' stop-color='#000'/></linearGradient>
"""


def wheel_maybach():
    """Mercedes-Maybach S-Serisi: yuvarlak, kalın krem deri, krom kol çerçeveleri, parlak siyah dokunmatik paneller, geniş yastık göbek."""
    W = Wheel(R=106, w=17, k=10)
    bk = ''
    b = rim_layers(W, 'url(#beige)', grip=False)
    b += W.stitch(2.2, '#9c8a6c', '2.2 1.8', .8) + W.stitch(W.w - 2.2, '#9c8a6c', '2.2 1.8', .8)
    for sx in (-1, 1):
        b += (f"<path d='M{sx * 30} -26C{sx * 52} -28 {sx * 76} -22 {sx * 92} -14L{sx * 93} 18C{sx * 76} 24 {sx * 54} 32 {sx * 32} 36Z' fill='url(#beigeH)' stroke='#8a7a60' stroke-width='.8'/>")
        b += f"<path d='M{sx * 34} -20C{sx * 54} -21 {sx * 72} -17 {sx * 86} -11L{sx * 87} 14C{sx * 72} 19 {sx * 54} 26 {sx * 36} 29Z' fill='url(#glass)' stroke='url(#chr)' stroke-width='1.8'/>"
        for i, (bx, by) in enumerate(((sx * 52, -10), (sx * 66, -8), (sx * 52, 4), (sx * 66, 6))):
            b += f"<rect x='{bx - 5}' y='{by - 3.4}' width='10' height='6.8' rx='1.6' fill='#141518' stroke='#3a3b40' stroke-width='.4'/>"
        b += f"<circle cx='{sx * 78}' cy='-1' r='4.2' fill='#101114' stroke='url(#chr)' stroke-width='.8'/>"
    b += "<path d='M-20 36C-24 58 -22 80 -14 100H14C22 80 24 58 20 36Z' fill='url(#beigeH)' stroke='#8a7a60' stroke-width='.8'/>"
    b += "<path d='M-12 44C-14 62 -12 78 -8 92H8C12 78 14 62 12 44Z' fill='url(#chr)' opacity='.9'/>"
    b += hub(rounded_rect(-40, -34, 80, 70, 30), 'url(#beigeH)', '#8a7a60')
    b += f"<path d='{rounded_rect(-34, -28, 68, 58, 25)}' fill='none' stroke='#9c8a6c' stroke-width='.6' stroke-dasharray='2 1.6'/>"
    return svg(bk + b, MAYBACH_DEFS)


def wheel_tourismo():
    """Mercedes Tourismo (otobüs): büyük ince yuvarlak simit, iki geniş kol, yamuk göbek, kol üstünde tuş adaları."""
    W = Wheel(R=110, w=12, k=10)
    bk = ''
    b = rim_layers(W, 'url(#rimL)', grip=True)
    b += W.stitch(1.6, '#3a3d44', '2 1.6', .7) + W.stitch(W.w - 1.6, '#3a3d44', '2 1.6', .7)
    for sx in (-1, 1):
        b += (f"<path d='M{sx * 34} -12C{sx * 60} -14 {sx * 84} -12 {sx * 100} -6L{sx * 100} 14C{sx * 84} 18 {sx * 60} 26 {sx * 38} 32Z' fill='url(#gbl)' stroke='#000' stroke-opacity='.6' stroke-width='.8'/>")
        b += f"<rect x='{sx * 62 - 15}' y='-10' width='30' height='24' rx='8' fill='#0e0f11' stroke='#2a2c31' stroke-width='1'/>"
        b += f"<circle cx='{sx * 62}' cy='2' r='6.5' fill='#17181b' stroke='#3c3f46' stroke-width='.8'/>"
        b += btn(sx * 62 - 10, -4, 6, 5, '') + btn(sx * 62 + 10, -4, 6, 5, '') + btn(sx * 62 - 10, 8, 6, 5, '') + btn(sx * 62 + 10, 8, 6, 5, '')
    b += hub("M-44 -30C-30 -38 30 -38 44 -30L36 40C20 50 -20 50 -36 40Z")
    return svg(bk + b)


BMW_DEFS = """
<linearGradient id='mtri' x1='0' y1='0' x2='1' y2='0'><stop offset='0' stop-color='#3fa9f5'/><stop offset='.333' stop-color='#3fa9f5'/><stop offset='.333' stop-color='#1c2a6e'/><stop offset='.666' stop-color='#1c2a6e'/><stop offset='.666' stop-color='#e22718'/><stop offset='1' stop-color='#e22718'/></linearGradient>
"""


def m_badge(x, y, s=1):
    return (f"<g transform='translate({x} {y}) scale({s})'><rect x='-11' y='-5' width='22' height='10' rx='2' fill='#0b0c0f' stroke='url(#chr)' stroke-width='.7'/>"
            "<path d='M-8.5 3.2L-6.2 -3.2H-4.6L-6.9 3.2Z' fill='#3fa9f5'/><path d='M-5.6 3.2L-3.3 -3.2H-1.7L-4 3.2Z' fill='#1c2a6e'/><path d='M-2.7 3.2L-.4 -3.2H1.2L-1.1 3.2Z' fill='#e22718'/>"
            "<text x='5.4' y='3.3' font-family='Arial Black,Arial' font-weight='900' font-style='italic' font-size='7.6' fill='#fff' text-anchor='middle'>M</text></g>")


def wheel_bmw_m():
    """BMW M (F80/F82 M3-M4): yuvarlak kalın Walknappa deri, M üç renkli dikiş, krom kollar, gümüş kulakçıklar, M rozeti."""
    W = Wheel(R=106, w=16, k=10)
    bk = ''
    b = rim_layers(W, 'url(#rimL)', perf=False)
    # M renkli dikiş: alt yarıda üç renk sırası
    b += W.stitch(2, '#3fa9f5', '2.4 1.8', 1, seg=(20, 160)) + W.stitch(W.w - 2, '#e22718', '2.4 1.8', 1, seg=(20, 160))
    b += W.stitch(2, '#5a5f69', '2.4 1.8', .9, seg=(160, 380)) + W.stitch(W.w - 2, '#5a5f69', '2.4 1.8', .9, seg=(160, 380))
    bk += paddle(-1, 'url(#chrh)', -56, 44, 11, 14) + paddle(1, 'url(#chrh)', -56, 44, 11, 14)
    b += sport_spokes(fill='url(#gbl)', trim='url(#chr)', bottom=None)
    b += "<path d='M-16 30L-9 100H-3L-8 30Z' fill='url(#chrh)' stroke='#000' stroke-opacity='.5' stroke-width='.6'/><path d='M16 30L9 100H3L8 30Z' fill='url(#chrh)' stroke='#000' stroke-opacity='.5' stroke-width='.6'/>"
    b += m_badge(0, 84, .9)
    b += hub(circle_path(36))
    b += "<circle r='33' fill='none' stroke='#2a2c31' stroke-width='.8'/>"
    for sx in (-1, 1):
        b += f"<rect x='{sx * 62 - 17}' y='-16' width='34' height='26' rx='5' fill='#0d0e10' stroke='url(#chr)' stroke-width='1.2'/>"
    b += btn(-70, -9, 12, 8, 'up') + btn(-54, -9, 12, 8, 'm1') + btn(-70, 3, 12, 8, 'dn') + btn(-54, 3, 12, 8, 'cc')
    b += btn(54, -9, 12, 8, 'vol') + btn(70, -9, 12, 8, 'm2') + btn(54, 3, 12, 8, 'tel') + btn(70, 3, 12, 8, 'mic')
    return svg(bk + b, BMW_DEFS)


def wheel_bmw_g():
    """BMW M (G80/G90 yeni nesil): hafif düz alt, kırmızı tepe işareti, kırmızı M1/M2 ve kırmızı kulakçıklar, karbon alt kol."""
    W = Wheel(R=106, w=15, fb=94, k=12)
    bk = ''
    b = rim_layers(W, 'url(#rimL)', perf=False)
    b += W.stitch(2, '#4a4e57', '2.4 1.8', .9) + W.stitch(W.w - 2, '#4a4e57', '2.4 1.8', .9)
    b += W.stitch(2, '#3fa9f5', '2.4 1.8', .9, seg=(60, 120))
    b += marker(W, '#e22718', 12)
    bk += paddle(-1, '#c8102e', -56, 42, 12, 14) + paddle(1, '#c8102e', -56, 42, 12, 14)
    b += ""
    b += sport_spokes(fill='url(#gbl)', trim='#2a2c31', bottom='Y', bottom_fill='url(#carb)')
    b += m_badge(0, 86, .85)
    b += hub("M-38 -26C-38 -40 38 -40 38 -26L34 26C30 40 -30 40 -34 26Z")
    for sx in (-1, 1):
        b += f"<rect x='{sx * 62 - 18}' y='-18' width='36' height='30' rx='6' fill='#0b0c0e' stroke='#33363d' stroke-width='1'/>"
    b += btn(-72, -10, 12, 8, 'up', '#c8102e') + btn(-56, -10, 12, 8, 'm1', '#c8102e') + btn(-72, 2, 12, 8, 'dn') + btn(-56, 2, 12, 8, 'cc')
    b += btn(56, -10, 12, 8, 'vol') + btn(72, -10, 12, 8, 'm2', '#c8102e') + btn(56, 2, 12, 8, 'tel') + btn(72, 2, 12, 8, 'mic')
    return svg(bk + b, BMW_DEFS)


PORSCHE_DEFS = """
<linearGradient id='alcG' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#2b2c30'/><stop offset='1' stop-color='#141517'/></linearGradient>
"""


def wheel_porsche():
    """Porsche Panamera özel yapım: karbon üst kenarda LED vites ışıkları ve ekran, alcantara yanlar, sarı dikiş ve tepe işareti, düz alt karbon."""
    W = Wheel(R=106, w=16, fb=88, ft=96, k=10)
    bk = ''
    b = rim_layers(W, 'url(#alcG)', top_mat='url(#carb)', bot_mat='url(#carb)', top_cut=-70, bot_cut=58, sides_alc=True, gloss=False)
    b += W.stitch(2, '#f5c400', '2.4 1.8', 1) + W.stitch(W.w - 2, '#f5c400', '2.4 1.8', 1)
    b += marker(W, '#f5c400', 8)
    # LED şerit ve küçük ekran (üst kenar)
    b += "<rect x='-19' y='-91.5' width='38' height='11' rx='2.4' fill='#050506' stroke='#33363c' stroke-width='.6'/><text x='-10.5' y='-83.6' font-family='Arial' font-weight='800' font-size='7' fill='#ff3b3b' text-anchor='middle'>3</text><text x='6' y='-84.2' font-family='Arial' font-weight='700' font-size='5.4' fill='#e9edf3' text-anchor='middle'>177</text>"
    leds = ['#2ee66b', '#2ee66b', '#2ee66b', '#ffcc00', '#ffcc00', '#ff3b3b', '#ff3b3b', '#3b8bff', '#3b8bff']
    for i, c in enumerate(leds):
        for side in (-1, 1):
            x = side * (26 + i * 5.6)
            yc = top_mid_y(W, x)
            b += f"<rect x='{x - 2.1:.1f}' y='{yc - 1.5:.1f}' width='4.2' height='3' rx='1' fill='{c}' filter='url(#glow)' opacity='.95'/>"
    bk += paddle(-1, 'url(#chrh)', -54, 46, 12, 16) + paddle(1, 'url(#chrh)', -54, 46, 12, 16)
    for sx in (-1, 1):
        b += (f"<path d='M{sx * 30} -18C{sx * 50} -22 {sx * 74} -20 {sx * 92} -12L{sx * 92} 6C{sx * 74} 12 {sx * 50} 22 {sx * 32} 26Z' fill='#0b0c0e' stroke='#000' stroke-width='.8'/>")
        b += f"<path d='M{sx * 36} -14C{sx * 54} -16 {sx * 72} -14 {sx * 86} -8' fill='none' stroke='#3a3d44' stroke-width='1.4'/>"
        b += f"<circle cx='{sx * 62}' cy='0' r='7' fill='#111214' stroke='#3a3d44' stroke-width='.8'/><circle cx='{sx * 62}' cy='0' r='3.2' fill='#1c1d20'/>"
        b += btn(sx * 80, -4, 9, 7, 'up' if sx < 0 else '+') + btn(sx * 80, 6, 9, 7, 'dn' if sx < 0 else '-')
    b += "<path d='M-10 26L-14 60Q-14 84 -8 96H8Q14 84 14 60L10 26Z' fill='#0b0c0e' stroke='#000' stroke-width='.8'/>"
    b += hub(circle_path(34))
    b += "<circle r='34' fill='none' stroke='#3a3d44' stroke-width='1.2'/>"
    return svg(bk + b, PORSCHE_DEFS)


def wheel_audi_r8():
    """Audi R8: düz alt, karbon üst ve alt, kırmızı tepe şeridi ve dikiş, delikli deri yanlar, kırmızı START düğmesi, büyük kulakçıklar."""
    W = Wheel(R=106, w=15, fb=86, k=9)
    bk = ''
    b = rim_layers(W, 'url(#rimL)', top_mat='url(#carb)', bot_mat='url(#carb)', perf=True, top_cut=-60, bot_cut=52)
    b += W.stitch(2, '#d0101e', '2.4 1.8', 1) + W.stitch(W.w - 2, '#d0101e', '2.4 1.8', 1)
    b += marker(W, '#d0101e', 6) + "<g transform='translate(-9 0)'>" + marker(W, '#d0101e', 2.5) + "</g>"
    for sx in (-1, 1):
        bk += (f"<path d='M{sx * 86} -30L{sx * 106} -92Q{sx * 110} -98 {sx * 113} -92L{sx * 118} -40Q{sx * 118} -32 {sx * 112} -28L{sx * 96} -8Z' fill='url(#carb)' stroke='#9aa0aa' stroke-width='.9'/>"
               f"<path d='M{sx * 104} -88L{sx * 112} -44' stroke='#fff' stroke-opacity='.18' stroke-width='1.4'/>")
    for sx in (-1, 1):
        b += (f"<path d='M{sx * 30} -16C{sx * 50} -20 {sx * 72} -18 {sx * 92} -10L{sx * 92} 10C{sx * 76} 16 {sx * 52} 24 {sx * 34} 28Z' fill='url(#gbl)' stroke='#000' stroke-width='.8'/>")
        b += f"<path d='M{sx * 33} -18C{sx * 52} -22 {sx * 72} -20 {sx * 90} -12' fill='none' stroke='url(#chr)' stroke-width='1.6'/>"
        b += f"<rect x='{sx * 62 - 16}' y='-12' width='32' height='22' rx='5' fill='#0d0e10' stroke='#2b2d33' stroke-width='.8'/>"
    b += btn(-70, -6, 11, 8, 'menu') + btn(-54, -6, 11, 8, 'l') + btn(-70, 4, 11, 8, 'ok') + btn(-54, 4, 11, 8, 'r')
    b += btn(54, -6, 11, 8, 'vol') + btn(70, -6, 11, 8, 'tel') + btn(54, 4, 11, 8, '+') + btn(70, 4, 11, 8, '-')
    b += "<circle cx='-46' cy='36' r='7.5' fill='#15161a' stroke='url(#chr)' stroke-width='1.1'/><circle cx='-46' cy='36' r='3' fill='#2a2c31'/>"
    b += "<circle cx='46' cy='36' r='8' fill='#d0101e' stroke='url(#chr)' stroke-width='1.2'/><text x='46' y='35.4' font-family='Arial' font-weight='800' font-size='3.2' fill='#fff' text-anchor='middle'>START</text><text x='46' y='39.2' font-family='Arial' font-weight='800' font-size='3.2' fill='#fff' text-anchor='middle'>STOP</text>"
    b += "<path d='M-9 28C-14 48 -14 70 -10 88H10C14 70 14 48 9 28Z' fill='url(#gbl)' stroke='#000' stroke-width='.8'/>"
    b += "<rect x='-8' y='72' width='16' height='8' rx='1.5' fill='#0b0c0e'/><text x='0' y='78.4' font-family='Arial Black,Arial' font-weight='900' font-size='6' fill='#fff' text-anchor='middle'>R8</text><path d='M-7 74h3' stroke='#d0101e' stroke-width='.8'/>"
    b += hub(rounded_rect(-36, -28, 72, 58, 16))
    return svg(bk + b)


def wheel_ferrari():
    """Ferrari (SF90 / Purosangue): düz üst ve alt, siyah deri + karbon, LED vites ışıkları, kırmızı ENGINE START, manettino, sarı kalkan göbekte."""
    W = Wheel(R=106, w=15, fb=86, ft=94, k=10, squash=1.02)
    bk = ''
    b = rim_layers(W, 'url(#rimL)', top_mat='url(#carb)', perf=True, top_cut=-74, bot_cut=60)
    b += W.stitch(2, '#2e7d32', '2.4 1.8', .8) + W.stitch(W.w - 2, '#2e7d32', '2.4 1.8', .8)
    leds = ['#2ee66b', '#2ee66b', '#2ee66b', '#ffcc00', '#ff3b3b', '#ff3b3b', '#ffcc00', '#2ee66b', '#2ee66b', '#2ee66b']
    for i, c in enumerate(leds):
        x = -40.5 + i * 9
        yc = top_mid_y(W, x)
        b += f"<rect x='{x - 3}' y='{yc - 1.5:.1f}' width='6' height='3' rx='1' fill='{c}' filter='url(#glow)'/>"
    bk += paddle(-1, 'url(#carb)', -60, 54, 13, 16, '#555') + paddle(1, 'url(#carb)', -60, 54, 13, 16, '#555')
    for sx in (-1, 1):
        b += (f"<path d='M{sx * 30} -22C{sx * 52} -26 {sx * 74} -22 {sx * 92} -14L{sx * 92} 12C{sx * 74} 20 {sx * 52} 30 {sx * 32} 34Z' fill='url(#gbl)' stroke='#000' stroke-width='.8'/>")
        b += f"<path d='M{sx * 40} -14L{sx * 80} -8' stroke='#2b2d33' stroke-width='6' stroke-linecap='round'/>"
        b += btn(sx * 54, -12, 10, 7, 'l' if sx < 0 else 'r') + btn(sx * 70, -10, 10, 7, 'menu' if sx < 0 else 'vol')
    b += "<circle cx='-50' cy='24' r='9' fill='#c8102e' stroke='url(#chr)' stroke-width='1.2'/><text x='-50' y='22.8' font-family='Arial' font-weight='800' font-size='3.1' fill='#fff' text-anchor='middle'>ENGINE</text><text x='-50' y='26.6' font-family='Arial' font-weight='800' font-size='3.1' fill='#fff' text-anchor='middle'>START</text>"
    b += "<circle cx='50' cy='24' r='9' fill='#15161a' stroke='url(#chr)' stroke-width='1.2'/><path d='M50 16v4' stroke='#e22718' stroke-width='1.6'/><circle cx='50' cy='24' r='3.4' fill='#2a2c31'/>"
    for i, c in enumerate(('#2e7d32', '#ffcc00', '#e22718', '#1e88e5', '#fff')):
        a = math.radians(200 + i * 35)
        b += f"<circle cx='{50 + 12 * math.cos(a):.1f}' cy='{24 + 12 * math.sin(a):.1f}' r='1.1' fill='{c}'/>"
    b += "<path d='M-12 34C-16 52 -16 70 -12 86H12C16 70 16 52 12 34Z' fill='url(#carb)' stroke='#000' stroke-width='.8'/>"
    b += hub("M-34 -30H34Q40 -30 40 -24V18Q40 34 26 38H-26Q-40 34 -40 18V-24Q-40 -30 -34 -30Z")
    return svg(bk + b)


WHEELS = {
    "default": wheel_default, "gti": wheel_gti, "rline": wheel_rline, "maybach": wheel_maybach, "tourismo": wheel_tourismo,
    "bmw_m": wheel_bmw_m, "bmw_g": wheel_bmw_g, "porsche": wheel_porsche, "audi_r8": wheel_audi_r8, "ferrari": wheel_ferrari,
}
