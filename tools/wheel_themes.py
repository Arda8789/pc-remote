# TactPad direksiyon temaları (v7.2) — build_themes.py içinde exec ile çalışır (T, U, grain, carbon, dots, beam... hazır).
# Her tema: araç içi atmosfer (arka plan), markaya özgü direksiyon çizimi (--wh-art), göbek logosu (--wh-logo),
# pedal / tuş / vites paneli malzemeleri.
from wheels import WHEELS as _WH


def _svgdoc(body, vb, par="xMidYMid slice"):
    return f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='{vb}' preserveAspectRatio='{par}'>{body}</svg>"


def tartan(base='#1b1b1d', red='#c8102e', grey='#8a8f99', tile=56):
    """VW GTI 'Clark' kareli koltuk kumaşı."""
    b = f"<rect width='{tile}' height='{tile}' fill='{base}'/>"
    for o, w, c, op in ((0, 14, red, .55), (28, 6, red, .35), (20, 1.4, grey, .5), (44, 1.4, '#fff', .25)):
        b += f"<rect x='{o}' width='{w}' height='{tile}' fill='{c}' fill-opacity='{op}'/><rect y='{o}' width='{tile}' height='{w}' fill='{c}' fill-opacity='{op}'/>"
    b += f"<path d='M0 0L{tile} {tile}' stroke='#000' stroke-opacity='.25' stroke-width='.6'/>"
    return U(_svgdoc(b, f"0 0 {tile} {tile}", "none"))


def honeycomb(col='#2a2b30', bg='#0c0c0e', s=10):
    h = s * 3 ** .5
    hexp = lambda cx, cy: " ".join(f"{cx + s * .92 * __import__('math').cos(__import__('math').radians(60 * i)):.1f},{cy + s * .92 * __import__('math').sin(__import__('math').radians(60 * i)):.1f}" for i in range(6))
    b = f"<rect width='{3 * s}' height='{h}' fill='{bg}'/>"
    for cx, cy in ((0, 0), (3 * s, 0), (1.5 * s, h / 2), (0, h), (3 * s, h)):
        b += f"<polygon points='{hexp(cx, cy)}' fill='none' stroke='{col}' stroke-width='1.6'/>"
    return U(_svgdoc(b, f"0 0 {3 * s} {h:.1f}", "none"))


def quilted(base='#ece2cf', line='#b49f7c', tile=40):
    """Maybach kapitone Nappa: her elmas dolgun (gölge + ışık), elmas dikiş ve delik dekorasyonu."""
    t = tile
    b = (f"<defs><radialGradient id='pf' cx='.5' cy='.38' r='.62'><stop offset='0' stop-color='#fffaf0'/><stop offset='.65' stop-color='{base}'/><stop offset='1' stop-color='#cdbb98'/></radialGradient></defs>"
         f"<rect width='{t}' height='{t}' fill='#d7c7a8'/>")
    for cx, cy in ((t / 2, t / 2), (0, 0), (t, 0), (0, t), (t, t)):
        b += f"<path d='M{cx} {cy - t / 2 + 1}L{cx + t / 2 - 1} {cy}L{cx} {cy + t / 2 - 1}L{cx - t / 2 + 1} {cy}Z' fill='url(#pf)'/>"
    b += (f"<path d='M0 0L{t} {t}M{t} 0L0 {t}' stroke='{line}' stroke-width='.9' stroke-dasharray='1.8 1.3'/>"
          f"<circle cx='{t / 2}' cy='{t / 4}' r='.7' fill='{line}'/><circle cx='{t / 2}' cy='{3 * t / 4}' r='.7' fill='{line}'/><circle cx='{t / 4}' cy='{t / 2}' r='.7' fill='{line}'/><circle cx='{3 * t / 4}' cy='{t / 2}' r='.7' fill='{line}'/>")
    return U(_svgdoc(b, f"0 0 {t} {t}", "none"))


def burmester():
    """Burmester 3D ses sistemi hoparlörü: delikli krom ızgara, ışıklı halka."""
    b = ("<defs><radialGradient id='r' cx='.4' cy='.3' r='.8'><stop offset='0' stop-color='#ffffff'/><stop offset='.5' stop-color='#c5cad2'/><stop offset='1' stop-color='#7d838c'/></radialGradient></defs>"
         "<circle cx='50' cy='50' r='48' fill='url(#r)'/><circle cx='50' cy='50' r='42' fill='#2a2b2e'/>")
    for ring in range(1, 8):
        rr = ring * 5.4
        n = int(6 + ring * 6)
        for i in range(n):
            a = 2 * math.pi * i / n
            b += f"<circle cx='{50 + rr * math.cos(a):.1f}' cy='{50 + rr * math.sin(a):.1f}' r='1.1' fill='#0e0f11'/>"
    b += "<circle cx='50' cy='50' r='44.5' fill='none' stroke='#ff9ccf' stroke-width='1.4' opacity='.85'/>"
    return U(_svgdoc(b, "0 0 100 100", "xMidYMid meet"))


def walnut():
    """Ceviz kaplama: yatay uzamış damar dokusu."""
    return U(_svgdoc("<filter id='w' x='0' y='0' width='100%' height='100%'><feTurbulence type='fractalNoise' baseFrequency='.004 .09' numOctaves='3' seed='7'/>"
                     "<feColorMatrix values='0 0 0 .55 .12  0 0 0 .32 .05  0 0 0 .18 .02  0 0 0 0 1'/></filter><rect width='800' height='120' filter='url(#w)'/>"
                     "<rect width='800' height='120' fill='url(#g)'/><defs><linearGradient id='g' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#fff' stop-opacity='.28'/><stop offset='.4' stop-color='#fff' stop-opacity='0'/><stop offset='1' stop-color='#000' stop-opacity='.3'/></linearGradient></defs>",
                     "0 0 800 120", "none"))


def perforation(col='#000', op=.5, tile=7, r=1):
    return U(_svgdoc(f"<circle cx='{tile / 2}' cy='{tile / 2}' r='{r}' fill='{col}' fill-opacity='{op}'/><circle cx='0' cy='0' r='{r}' fill='{col}' fill-opacity='{op}'/><circle cx='{tile}' cy='0' r='{r}' fill='{col}' fill-opacity='{op}'/><circle cx='0' cy='{tile}' r='{r}' fill='{col}' fill-opacity='{op}'/><circle cx='{tile}' cy='{tile}' r='{r}' fill='{col}' fill-opacity='{op}'/>",
                     f"0 0 {tile} {tile}", "none"))


def coach_cockpit():
    """Tourismo · Gündüz Ekspres (v8, sıfırdan): aydınlık, ferah, modern lüks otobüs sürücü yeri.
    Panoramik ön cam: sabah ışığı, yumuşak bulutlar, mavi dağlar, gölde yansıma; cama düşen güneş parlaması.
    Torpido: mat antrasit güneşlik + fırçalanmış alüminyum şerit + turkuaz ambiyans; yüzen cam ekran adası (sağda)."""
    import math as _m
    b = ("<defs>"
         "<linearGradient id='sk' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#4f8fd6'/><stop offset='.5' stop-color='#9cc8ef'/><stop offset='.82' stop-color='#e6f1fb'/><stop offset='1' stop-color='#fff4e2'/></linearGradient>"
         "<radialGradient id='sun' cx='.5' cy='.5' r='.5'><stop offset='0' stop-color='#fffdf5'/><stop offset='.25' stop-color='#fff3cf' stop-opacity='.9'/><stop offset='1' stop-color='#ffe1a6' stop-opacity='0'/></radialGradient>"
         "<linearGradient id='m1' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#7d9dc4'/><stop offset='1' stop-color='#a9c2de'/></linearGradient>"
         "<linearGradient id='m2' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#4f6f8f'/><stop offset='1' stop-color='#6f8aa6'/></linearGradient>"
         "<linearGradient id='lake' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#9fc4e6'/><stop offset='1' stop-color='#5e88b4'/></linearGradient>"
         "<linearGradient id='visor' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#3b3f46'/><stop offset='.25' stop-color='#262a30'/><stop offset='1' stop-color='#15171b'/></linearGradient>"
         "<linearGradient id='low' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#2f3238'/><stop offset='1' stop-color='#17191d'/></linearGradient>"
         "<linearGradient id='alu' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#f4f6f8'/><stop offset='.45' stop-color='#b7bdc6'/><stop offset='.55' stop-color='#8d949e'/><stop offset='1' stop-color='#d7dce2'/></linearGradient>"
         "<pattern id='brush' width='200' height='4' patternUnits='userSpaceOnUse'><rect width='200' height='4' fill='none'/><path d='M0 1H200M0 3H200' stroke='#fff' stroke-opacity='.12' stroke-width='.4'/></pattern>"
         "<linearGradient id='tl' x1='0' y1='0' x2='1' y2='0'><stop offset='0' stop-color='#2ad4c8' stop-opacity='0'/><stop offset='.2' stop-color='#2ad4c8'/><stop offset='.5' stop-color='#8ff6ee'/><stop offset='.8' stop-color='#2ad4c8'/><stop offset='1' stop-color='#2ad4c8' stop-opacity='0'/></linearGradient>"
         "<linearGradient id='gl' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#1b2430' stop-opacity='.92'/><stop offset='1' stop-color='#0b1017' stop-opacity='.96'/></linearGradient>"
         "<linearGradient id='ref' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#fff' stop-opacity='.35'/><stop offset='.45' stop-color='#fff' stop-opacity='0'/></linearGradient>"
         "<filter id='b3' x='-50%' y='-50%' width='200%' height='200%'><feGaussianBlur stdDeviation='3'/></filter>"
         "<filter id='b8' x='-50%' y='-300%' width='200%' height='700%'><feGaussianBlur stdDeviation='7'/></filter>"
         "<filter id='cl' x='-20%' y='-50%' width='140%' height='200%'><feGaussianBlur stdDeviation='6'/></filter>"
         "</defs>")
    # ---- panoramik ön cam (0..175)
    b += "<rect width='800' height='175' fill='url(#sk)'/>"
    for cx, cy, rx, ry, op in ((150, 52, 90, 16, .85), (230, 44, 60, 12, .7), (560, 36, 110, 18, .8), (690, 60, 70, 12, .6), (380, 70, 80, 10, .5)):
        b += f"<ellipse cx='{cx}' cy='{cy}' rx='{rx}' ry='{ry}' fill='#ffffff' opacity='{op}' filter='url(#cl)'><animate attributeName='cx' values='{cx};{cx + 18};{cx}' dur='{40 + cx % 17}s' repeatCount='indefinite'/></ellipse>"
    b += "<circle cx='610' cy='118' r='70' fill='url(#sun)'/><circle cx='610' cy='118' r='12' fill='#fffdf3'/>"
    b += "<path d='M0 132C70 112 120 120 180 98C230 82 270 104 320 96C380 86 420 70 480 84C540 98 590 92 650 78C710 66 760 86 800 92V175H0Z' fill='url(#m1)'/>"
    b += "<path d='M0 150C90 136 160 144 240 128C320 114 380 136 450 130C520 124 600 112 680 126C730 134 770 130 800 134V175H0Z' fill='url(#m2)'/>"
    b += "<path d='M0 158H800V175H0Z' fill='url(#lake)'/><path d='M560 160H660' stroke='#fff7df' stroke-width='2' opacity='.7'/><path d='M585 166H640' stroke='#fff7df' stroke-width='1.4' opacity='.5'/>"
    # cam yansıması ve güneş parlaması çizgileri
    b += "<path d='M0 0H800V175H0Z' fill='url(#ref)' opacity='.35'/>"
    b += "<path d='M560 0L470 175M600 0L520 175' stroke='#fff' stroke-opacity='.10' stroke-width='18'/>"
    # ince ön cam çerçevesi ve iç dikiz aynası (ortada, modern çerçevesiz)
    b += "<path d='M0 0H800V10H0Z' fill='#1d2026'/><rect x='352' y='8' width='96' height='26' rx='8' fill='#15181d' stroke='#3a3f48'/><rect x='357' y='12' width='86' height='18' rx='5' fill='#33475e'/><rect x='357' y='12' width='86' height='7' rx='4' fill='#fff' opacity='.10'/>"
    b += "<path d='M0 0H20L8 175H0Z' fill='#1d2026'/><path d='M800 0H780L792 175H800Z' fill='#1d2026'/>"
    # ---- torpido: güneşlik yayı
    b += "<path d='M0 186C170 170 300 164 400 164C500 164 630 170 800 186V224C630 210 500 204 400 204C300 204 170 210 0 224Z' fill='url(#visor)'/>"
    b += "<path d='M0 186C170 170 300 164 400 164C500 164 630 170 800 186' fill='none' stroke='#5a606a' stroke-width='1.2'/>"
    # cama yansıyan torpido (aydınlık camlarda gerçekçi)
    b += "<path d='M0 175C170 162 300 158 400 158C500 158 630 162 800 175' fill='none' stroke='#2a2e35' stroke-width='6' opacity='.25'/>"
    # alüminyum şerit (tam genişlik) + turkuaz ambiyans altında
    b += "<path d='M0 224C170 210 300 204 400 204C500 204 630 210 800 224V236C630 222 500 216 400 216C300 216 170 222 0 236Z' fill='url(#alu)'/>"
    b += "<path d='M0 224C170 210 300 204 400 204C500 204 630 210 800 224V236C630 222 500 216 400 216C300 216 170 222 0 236Z' fill='url(#brush)'/>"
    b += "<path d='M0 240C170 226 300 220 400 220C500 220 630 226 800 240' fill='none' stroke='url(#tl)' stroke-width='6' filter='url(#b8)'><animate attributeName='opacity' values='1;.6;1' dur='6s' repeatCount='indefinite'/></path>"
    b += "<path d='M0 240C170 226 300 220 400 220C500 220 630 226 800 240' fill='none' stroke='url(#tl)' stroke-width='1.4'/>"
    # alt torpido
    b += "<path d='M0 242C170 228 300 222 400 222C500 222 630 228 800 242V400H0Z' fill='url(#low)'/>"
    # ---- yüzen cam ekran adası (sağ, vites/pedal alanının üst kenarında görünür)
    b += "<g><rect x='560' y='246' width='224' height='70' rx='14' fill='url(#gl)' stroke='#3a4656' stroke-width='1.2'/><rect x='560' y='246' width='224' height='26' rx='14' fill='#fff' opacity='.06'/>"
    b += "<path d='M576 302C600 284 618 280 640 270C660 262 676 262 694 256' stroke='#2ad4c8' stroke-width='2.6' fill='none' stroke-linecap='round'/><circle cx='640' cy='270' r='3.4' fill='#fff'><animate attributeName='r' values='2.6;4.2;2.6' dur='2s' repeatCount='indefinite'/></circle>"
    b += "<text x='712' y='268' font-family='Arial' font-weight='700' font-size='15' fill='#eafffd'>142</text><text x='746' y='268' font-family='Arial' font-size='7' fill='#8fb9b6'>km</text>"
    b += "<text x='712' y='286' font-family='Arial' font-size='7.5' fill='#8fb9b6'>Ankara · 1 sa 34 dk</text>"
    b += "<rect x='712' y='294' width='58' height='4' rx='2' fill='#22303a'/><rect x='712' y='294' width='38' height='4' rx='2' fill='#2ad4c8'/></g>"
    # gösterge (direksiyonun arkasında, kollar arasından görünür)
    b += "<rect x='86' y='244' width='172' height='72' rx='14' fill='url(#gl)' stroke='#3a4656' stroke-width='1.2'/>"
    for cx, val, col in ((126, .58, '#2ad4c8'), (218, .3, '#9ad7ff')):
        b += f"<circle cx='{cx}' cy='282' r='26' fill='none' stroke='#22303a' stroke-width='4'/>"
        a1 = _m.radians(140 + 260 * val)
        b += f"<path d='M{cx + 26 * _m.cos(_m.radians(140)):.1f} {282 + 26 * _m.sin(_m.radians(140)):.1f}A26 26 0 {1 if 260 * val > 180 else 0} 1 {cx + 26 * _m.cos(a1):.1f} {282 + 26 * _m.sin(a1):.1f}' fill='none' stroke='{col}' stroke-width='4' stroke-linecap='round'/>"
    b += "<text x='126' y='287' font-family='Arial' font-weight='700' font-size='13' fill='#fff' text-anchor='middle'>88</text><text x='172' y='287' font-family='Arial' font-weight='800' font-size='15' fill='#2ad4c8' text-anchor='middle'>D</text>"
    # alt kenar: kapı tarafı yumuşak panel ve zemin
    b += "<path d='M0 360H800V400H0Z' fill='#0e0f12'/><path d='M0 360H800' stroke='#2a2e35' stroke-width='1'/>"
    return U(_svgdoc(b, "0 0 800 400", "xMidYMax slice"))


def audi_sport(red='#d0101e', grey='#3a3c42'):
    """Audi Sport paralelkenar motifi."""
    b = ""
    for i, (c, op) in enumerate(((red, .9), (grey, .9), (red, .55), (grey, .6))):
        x = i * 34
        b += f"<path d='M{x} 120L{x + 60} 0H{x + 80}L{x + 20} 120Z' fill='{c}' fill-opacity='{op}'/>"
    return U(_svgdoc(b, "0 0 240 120", "xMinYMax meet"))


def m_stripes(h=6):
    return f"linear-gradient(90deg,#3fa9f5 0 33.3%,#1c2a6e 33.3% 66.6%,#e22718 66.6%) 0 100%/100% {h}px no-repeat"


def tricolore(h=4):
    return f"linear-gradient(90deg,#009246 0 33.3%,#f4f5f0 33.3% 66.6%,#ce2b37 66.6%) 0 100%/100% {h}px no-repeat"


CHROME_LOGO = "linear-gradient(160deg,#ffffff 0%,#c9ced6 35%,#7a808a 55%,#eef1f4 70%,#8a9099 100%)"


# logo, göbekteki yuvanın (tools/process_wheels.py ölçer) içinde bu oranda yer kaplar
LOGO_SIZE = {"bmw_m": "94%", "bmw_g": "94%", "maybach": "64%", "porsche": "50%", "ferrari": "128% auto",
             "audi_r8": "92%", "gti": "76%", "rline": "76%", "tourismo": "96%"}
_META = json.loads((Path(__file__).resolve().parent / "wheel_art" / "meta.json").read_text()) if (Path(__file__).resolve().parent / "wheel_art" / "meta.json").exists() else {}
# direksiyonun üstüne düşen (dönmeyen) ortam ışığı rengi: direksiyon arka planla bütünleşir
LOGO_SCALE = {"ferrari": .8}   # rozetin yuva içindeki boyutu (Ferrari sarı diski yuvadan küçük)
TINT = {"bmw_m": "rgba(63,169,245,.03)", "bmw_g": "rgba(226,39,24,.03)", "maybach": "rgba(255,180,150,.03)", "porsche": "rgba(245,196,0,.02)",
        "ferrari": "rgba(220,20,30,.04)", "audi_r8": "rgba(208,16,30,.03)", "gti": "rgba(200,16,46,.03)", "rline": "rgba(10,160,255,.03)",
        "tourismo": "rgba(255,240,210,.03)"}
RASTER = {}   # tema → (dosya adı, bayt): Gemini ile çizilip tools/process_wheels.py ile hazırlanan direksiyon fotoğrafları
_ART = Path(__file__).resolve().parent / "wheel_art"


def WT(name, wheel, logo_key, logo_mode, vars, extra, logo_size='70%'):
    """Direksiyon teması: ortak alanlar + direksiyon görseli (fotoğraf varsa o, yoksa SVG çizim) + göbek logosu."""
    v = dict(vars)
    photo = _ART / f"{wheel}.webp"
    if photo.exists():
        data = photo.read_bytes()
        fn = "wheel-" + hashlib.sha1(data).hexdigest()[:10] + ".webp"
        RASTER[name] = (fn, data)
        v["--wh-art"] = f'url("@T/{fn}")'
        logo_size = LOGO_SIZE.get(name, logo_size)
        an = (_META.get(wheel) or {}).get("anchor")
        if an:                                  # dönme merkezi = logo merkezi (görsel logo yuvasına göre ortalanmış)
            v["--wr-x"] = f"{an['ox'] * 100:.2f}%"
            v["--wr-y"] = f"{an['oy'] * 100:.2f}%"
            v["--wr-k"] = f"{an['k']:.4f}"
            v["--wl-x"] = "0%"
            v["--wl-y"] = "0%"
            v["--wl-d"] = f"{an['r'] * 200 * LOGO_SCALE.get(name, 1):.2f}%"
    else:
        v["--wh-art"] = U(_WH[wheel]())
    v["--wl-size"] = logo_size
    if name in TINT:
        v["--wh-tint"] = f"linear-gradient({TINT[name]},{TINT[name]})"
    css = f"[data-th={name}] .wh-rot>svg{{display:none}}\n"
    if logo_mode == 'mono':      # renkli logoyu krom/siyah rozete çevir (VW)
        css += (f"body.pk-{logo_key}[data-th={name}] #wheelui.wl-theme .wh-logo{{background:var(--pk-{logo_key}) center/{logo_size} no-repeat;"
                f"filter:grayscale(1) brightness(1.25) contrast(1.15) drop-shadow(0 1px 2px rgba(0,0,0,.7))}}\n")
    elif logo_mode == 'chrome':
        css += (f"body.pk-{logo_key}[data-th={name}] #wheelui.wl-theme .wh-logo{{background:{CHROME_LOGO};-webkit-mask:var(--pk-{logo_key}) center/{logo_size} no-repeat;mask:var(--pk-{logo_key}) center/{logo_size} no-repeat;filter:drop-shadow(0 1px 1px rgba(0,0,0,.6))}}\n")
    elif name == "ferrari":
        css += f"body.pk-{logo_key}[data-th={name}] #wheelui.wl-theme .wh-logo{{background:#ffcc00 var(--pk-{logo_key}) 50% 44%/{logo_size} no-repeat;box-shadow:inset 0 0 0 1.5px rgba(0,0,0,.55),inset 0 2px 6px rgba(255,255,255,.35);filter:drop-shadow(0 1px 2px rgba(0,0,0,.6))}}\n"
    else:
        css += f"body.pk-{logo_key}[data-th={name}] #wheelui.wl-theme .wh-logo{{background:var(--pk-{logo_key}) center/{logo_size} no-repeat;filter:drop-shadow(0 1px 2px rgba(0,0,0,.6))}}\n"
    T(name, v, css + extra)


DARK_PED = "linear-gradient(180deg,rgba(255,255,255,.10),rgba(255,255,255,0) 40%),linear-gradient(180deg,#1d1e22,#0b0b0d)"
ALU_PED = (f"{perforation('#000', .55, 7, 1.15)} 0 0/7px 7px,linear-gradient(180deg,rgba(255,255,255,.35),rgba(255,255,255,0) 30%),"
           "linear-gradient(90deg,#8d939c,#d9dde3 30%,#f2f4f7 50%,#c3c8d0 70%,#7f858e)")

# ---------------- VW GOLF GTI
WT("gti", "gti", "vw", "chrome", {
    "--bg": "radial-gradient(70% 60% at 50% 110%,rgba(200,16,46,.30),transparent 70%),linear-gradient(180deg,#151517 0%,#0b0b0c 100%)",
    "--deco1": f"{tartan()} 0 0/56px 56px",
    "--deco2": f"{honeycomb()} 0 0/30px 26px",
    "--deco3": "linear-gradient(180deg,transparent calc(100% - 5px),#c8102e calc(100% - 5px)),radial-gradient(ellipse at 30% 50%,transparent 40%,rgba(0,0,0,.75))",
    "--emblem": "none", "--em-op": "0", "--acc": "#e3262f", "--acc2": "#8a0f16",
    "--disp": "'Avenir Next','SF Pro Display','Segoe UI',sans-serif",
    "--c-bg": "linear-gradient(180deg,rgba(255,255,255,.10),rgba(255,255,255,0) 50%),linear-gradient(180deg,#1f2023,#0c0c0e)", "--c-bd": "rgba(227,38,47,.45)", "--c-fg": "#f3f4f6",
    "--c-sh": "inset 0 1px 0 rgba(255,255,255,.14),inset 0 -2px 5px rgba(0,0,0,.6),0 10px 24px rgba(0,0,0,.6)",
    "--c-on": "linear-gradient(180deg,#ff4a52,#b3121c)", "--c-on-bd": "#ffb3b7", "--glow": "rgba(240,40,50,.6)",
    "--tp-bg": "linear-gradient(180deg,#1f2023,#0c0c0e)", "--tp-fg": "#fff", "--muted": "rgba(220,222,228,.7)", "--menu-bg": "rgba(10,10,12,.82)",
    "--ped-bg": ALU_PED, "--ped-bd": "rgba(255,255,255,.35)", "--ped-fg": "#111",
    "--sh-panel": f"{honeycomb('#26272c', '#101012', 7)} 0 0/21px 18px",
}, """
[data-th=gti] #deco .d1{opacity:.22;-webkit-mask:linear-gradient(0deg,#000,transparent 70%);mask:linear-gradient(0deg,#000,transparent 70%)}
[data-th=gti] #deco .d2{opacity:.5;-webkit-mask:linear-gradient(180deg,#000,transparent 45%);mask:linear-gradient(180deg,#000,transparent 45%)}
[data-th=gti] #deco .a1{display:block;left:0;right:0;bottom:0;height:5px;top:auto;background:linear-gradient(90deg,transparent,#ff5a64,transparent);background-size:40% 100%;background-repeat:no-repeat;animation:wt-run 3.2s linear infinite;filter:drop-shadow(0 0 6px #ff3040)}
""", '64%')

# ---------------- VW R-LINE
WT("rline", "rline", "vw", "chrome", {
    "--bg": "radial-gradient(60% 60% at 80% 0%,rgba(10,160,255,.18),transparent 70%),linear-gradient(180deg,#101318 0%,#07080b 100%)",
    "--deco1": f"{perforation('#000', .55, 7, 1)} 0 0/7px 7px",
    "--deco2": "linear-gradient(90deg,transparent 0 6%,rgba(10,160,255,.0) 6%),linear-gradient(180deg,transparent calc(100% - 3px),#0aa0ff calc(100% - 3px))",
    "--deco3": "radial-gradient(ellipse at 30% 50%,transparent 40%,rgba(0,0,0,.7))",
    "--emblem": "none", "--em-op": "0", "--acc": "#0aa0ff", "--acc2": "#0a3c7a",
    "--disp": "'Avenir Next','SF Pro Display','Segoe UI',sans-serif",
    "--c-bg": "linear-gradient(180deg,rgba(255,255,255,.10),rgba(255,255,255,0) 50%),linear-gradient(180deg,#1a1d23,#0a0b0e)", "--c-bd": "rgba(10,160,255,.35)", "--c-fg": "#eef4fb",
    "--c-sh": "inset 0 1px 0 rgba(255,255,255,.14),inset 0 -2px 5px rgba(0,0,0,.6),0 10px 24px rgba(0,0,0,.6)",
    "--c-on": "linear-gradient(180deg,#3ab6ff,#0a5fae)", "--c-on-bd": "#bfe6ff", "--glow": "rgba(10,160,255,.6)",
    "--tp-bg": "linear-gradient(180deg,#1a1d23,#0a0b0e)", "--tp-fg": "#fff", "--muted": "rgba(200,215,235,.7)", "--menu-bg": "rgba(8,10,14,.82)",
    "--ped-bg": ALU_PED, "--ped-bd": "rgba(255,255,255,.35)", "--ped-fg": "#111",
}, """
[data-th=rline] #deco .d1{opacity:.6}
[data-th=rline] #deco .a1{display:block;left:-10%;right:-10%;top:auto;bottom:0;height:40%;background:radial-gradient(60% 100% at 50% 100%,rgba(10,160,255,.22),transparent 70%);animation:tp-pulse 4s ease-in-out infinite}
[data-th=rline] #deco .a2{display:block;left:0;right:0;bottom:0;height:3px;top:auto;background:linear-gradient(90deg,transparent,#8fd6ff,transparent);background-size:35% 100%;background-repeat:no-repeat;animation:wt-run 3.6s linear infinite}
""", '64%')

# ---------------- MERCEDES-MAYBACH
WT("maybach", "maybach", "maybach", "color", {
    "--bg": "linear-gradient(180deg,#efe6d6 0%,#e2d5bd 55%,#cbb999 100%)",
    "--deco1": f"{quilted()} 0 0/40px 40px",
    "--deco2": f"{walnut()} 0 62%/100% 18% no-repeat,linear-gradient(180deg,transparent calc(62% - 2px),#d9dde3 calc(62% - 2px) 62%,transparent 62%,transparent calc(80% - 0px),#d9dde3 80% calc(80% + 1.5px),transparent calc(80% + 1.5px))",
    "--deco3": "linear-gradient(180deg,transparent calc(80% + 1.5px),rgba(255,120,180,.55) calc(80% + 1.5px) calc(80% + 3.5px),transparent calc(80% + 3.5px)),radial-gradient(ellipse at 30% 45%,transparent 45%,rgba(60,40,20,.35))",
    "--emblem": "none", "--em-op": "0", "--acc": "#b08d57", "--acc2": "#6d5434",
    "--disp": "'Didot','Bodoni 72','Optima','Avenir Next',serif",
    "--c-bg": "linear-gradient(180deg,rgba(255,255,255,.55),rgba(255,255,255,.1) 55%),linear-gradient(180deg,#f2eadb,#d8c9ad)", "--c-bd": "rgba(140,120,90,.55)", "--c-fg": "#3a2e1f",
    "--c-sh": "inset 0 1px 0 rgba(255,255,255,.9),inset 0 -2px 5px rgba(120,90,50,.25),0 8px 20px rgba(80,60,30,.3)",
    "--c-on": "linear-gradient(180deg,#d9c39b,#b39566)", "--c-on-bd": "#fff7e6", "--glow": "rgba(255,170,210,.55)",
    "--tp-bg": "linear-gradient(180deg,#f2eadb,#d8c9ad)", "--tp-fg": "#3a2e1f", "--muted": "rgba(80,62,40,.75)", "--menu-bg": "rgba(250,244,232,.86)",
    "--ped-bg": "linear-gradient(180deg,rgba(255,255,255,.5),rgba(255,255,255,0) 30%),repeating-linear-gradient(180deg,#c9ced6 0 2px,#e9ecf0 2px 9px),linear-gradient(90deg,#9aa0a8,#eef1f4 50%,#9aa0a8)",
    "--ped-bd": "rgba(140,120,90,.6)", "--ped-fg": "#2a2219",
}, """
[data-th=maybach] #deco .d1{opacity:.9;-webkit-mask:linear-gradient(180deg,#000 0 60%,transparent 62%);mask:linear-gradient(180deg,#000 0 60%,transparent 62%)}
[data-th=maybach] #deco .d2{animation:mb-wood 9s ease-in-out infinite alternate}
@keyframes mb-wood{from{filter:brightness(.96) saturate(1)}to{filter:brightness(1.06) saturate(1.1)}}

[data-th=maybach] #deco .a1{display:block;left:0;right:0;top:calc(80% + 1px);height:3px;background:linear-gradient(90deg,transparent,#ffd0e6,transparent);background-size:30% 100%;background-repeat:no-repeat;animation:wt-run 6s ease-in-out infinite;filter:drop-shadow(0 0 6px #ff8ac0)}
[data-th=maybach] #deco .a2{display:block;left:0;right:0;top:62%;height:18%;background:linear-gradient(100deg,transparent 35%,rgba(255,240,220,.0) 42%,rgba(255,244,230,.55) 50%,rgba(255,240,220,0) 58%,transparent 65%);animation:tp-sweep 7s ease-in-out infinite}
[data-th=maybach] .wh-dot{box-shadow:none}
[data-th=maybach] .wh-items .wh-act{--sw-bezel:#b08d57;color:#3a2e1f;--sw-ic:#5a4630;border-color:rgba(140,110,70,.35);
  background:radial-gradient(120% 90% at 50% -10%,rgba(255,255,255,.9),transparent 55%),linear-gradient(180deg,#fbf6ec 0%,#e6d8bd 60%,#cdb88f 100%);
  box-shadow:inset 0 1px 0 #fff,inset 0 -3px 6px rgba(120,90,50,.25),0 0 0 1.5px rgba(120,90,50,.35),0 0 0 3px #d9dde3,0 8px 16px rgba(80,60,30,.25)}
[data-th=maybach] .wh-items .wh-act svg{filter:none}
[data-th=maybach] .wh-items .wh-act .act-l{color:#5a4630;text-shadow:0 1px 0 rgba(255,255,255,.7)}
[data-th=maybach] .wh-act[data-a=indL],[data-th=maybach] .wh-act[data-a=indR]{--sw-ic:#2f7a4a}
""", '62%')

# ---------------- MERCEDES TOURISMO (otobüs)
WT("tourismo", "tourismo", "mercedes", "chrome", {
    "--bg": "#17191d",
    "--deco1": f"{coach_cockpit()} center bottom/cover no-repeat",
    "--deco2": "radial-gradient(60% 30% at 70% 0%,rgba(255,244,214,.25),transparent 70%)",
    "--deco3": "radial-gradient(ellipse at 40% 55%,transparent 60%,rgba(0,0,0,.35))",
    "--emblem": "none", "--em-op": "0", "--acc": "#2ad4c8", "--acc2": "#127a86",
    "--disp": "'Avenir Next','SF Pro Display','Segoe UI',sans-serif",
    "--c-bg": "linear-gradient(180deg,rgba(255,255,255,.10),rgba(255,255,255,0) 50%),linear-gradient(180deg,#2d3036,#16181c)", "--c-bd": "rgba(170,200,205,.28)", "--c-fg": "#eefcfb",
    "--c-sh": "inset 0 1px 0 rgba(255,255,255,.14),inset 0 -2px 5px rgba(0,0,0,.55),0 8px 20px rgba(0,0,0,.45)",
    "--c-on": "linear-gradient(180deg,#46e3d7,#127a86)", "--c-on-bd": "#c8fffa", "--glow": "rgba(42,212,200,.55)",
    "--tp-bg": "linear-gradient(180deg,#2d3036,#16181c)", "--tp-fg": "#fff", "--muted": "rgba(205,225,228,.75)", "--menu-bg": "rgba(20,23,28,.82)",
    "--ped-bg": "linear-gradient(180deg,rgba(255,255,255,.12),rgba(255,255,255,0) 30%),repeating-linear-gradient(180deg,#24272c 0 4px,#34383f 4px 9px)", "--ped-bd": "rgba(170,200,205,.35)",
    "--sh-panel": "linear-gradient(180deg,#24272d,#121417)",
}, """
[data-th=tourismo] #deco .d2{animation:tp-pulse 8s ease-in-out infinite}
""", '64%')

# ---------------- BMW M (F serisi)
WT("bmw_m", "bmw_m", "bmw", "color", {
    "--bg": "radial-gradient(60% 50% at 20% 0%,rgba(63,169,245,.16),transparent 65%),radial-gradient(50% 50% at 100% 100%,rgba(226,39,24,.12),transparent 65%),linear-gradient(165deg,#121419,#07080b)",
    "--deco1": f"{carbon(.5, '#0c0d11', '#15161c', '#101117', '#131419', '#0e0f13', '#17181d')}",
    "--deco2": m_stripes(7),
    "--deco3": f"{grain(.03)},radial-gradient(ellipse at 30% 45%,transparent 45%,rgba(0,0,0,.7))",
    "--emblem": "none", "--em-op": "0", "--acc": "#3fa9f5", "--acc2": "#e22718",
    "--disp": "'BMW Type Next','Avenir Next','SF Pro Display','Segoe UI',sans-serif",
    "--c-bg": "linear-gradient(180deg,rgba(255,255,255,.10),rgba(255,255,255,0) 45%),linear-gradient(180deg,#1b1e25,#0b0c10)", "--c-bd": "rgba(150,190,240,.28)", "--c-fg": "#eef4fb",
    "--c-sh": "inset 0 1px 0 rgba(255,255,255,.2),inset 0 -2px 4px rgba(0,0,0,.6),0 10px 24px rgba(0,0,0,.6)",
    "--c-on": "linear-gradient(180deg,rgba(63,169,245,.45),rgba(63,169,245,.08) 70%),linear-gradient(180deg,#1b2330,#0b0d12)", "--c-on-bd": "#8fd0ff", "--glow": "rgba(80,175,255,.6)",
    "--tp-bg": "linear-gradient(180deg,#1b1e25,#0b0c10)", "--tp-fg": "#eef4fb", "--muted": "rgba(190,205,225,.72)", "--menu-bg": "rgba(6,7,10,.82)",
    "--ped-bg": ALU_PED, "--ped-bd": "rgba(255,255,255,.4)", "--ped-fg": "#111",
}, """
[data-th=bmw_m] #deco .d1{opacity:.75}
[data-th=bmw_m] #deco .d2{filter:drop-shadow(0 0 8px rgba(63,169,245,.6))}
[data-th=bmw_m] #deco .a1{display:block;inset:0;background:linear-gradient(100deg,transparent 0 40%,rgba(200,230,255,.08) 46%,rgba(230,245,255,.2) 50%,rgba(200,230,255,.08) 54%,transparent 60% 100%);animation:tp-sweep 5s ease-in-out infinite}
[data-th=bmw_m] #deco .a2{display:block;left:0;top:auto;bottom:0;height:7px;width:22%;background:linear-gradient(90deg,transparent,rgba(255,255,255,.9) 50%,transparent);opacity:.7;animation:bmw-run 3.4s cubic-bezier(.5,0,.5,1) infinite}
""", '64%')

# ---------------- BMW M (G serisi)
WT("bmw_g", "bmw_g", "bmw", "color", {
    "--bg": "radial-gradient(55% 50% at 85% 0%,rgba(226,39,24,.20),transparent 65%),linear-gradient(170deg,#0f1013,#060607)",
    "--deco1": f"{carbon(.5, '#0b0b0d', '#141418', '#0f0f12', '#121215', '#0d0d10', '#16161a')}",
    "--deco2": "linear-gradient(180deg,transparent calc(100% - 4px),#e22718 calc(100% - 4px))",
    "--deco3": f"{grain(.03)},radial-gradient(ellipse at 30% 45%,transparent 45%,rgba(0,0,0,.75))",
    "--emblem": "none", "--em-op": "0", "--acc": "#e22718", "--acc2": "#7a0d08",
    "--disp": "'BMW Type Next','Avenir Next','SF Pro Display','Segoe UI',sans-serif",
    "--c-bg": "linear-gradient(180deg,rgba(255,255,255,.08),rgba(255,255,255,0) 45%),linear-gradient(180deg,#17181c,#08080a)", "--c-bd": "rgba(226,39,24,.4)", "--c-fg": "#f2f3f5",
    "--c-sh": "inset 0 1px 0 rgba(255,255,255,.14),inset 0 -2px 4px rgba(0,0,0,.6),0 10px 24px rgba(0,0,0,.6)",
    "--c-on": "linear-gradient(180deg,#ff4b3a,#a3140b)", "--c-on-bd": "#ffc2bb", "--glow": "rgba(226,39,24,.6)",
    "--tp-bg": "linear-gradient(180deg,#17181c,#08080a)", "--tp-fg": "#fff", "--muted": "rgba(220,215,215,.7)", "--menu-bg": "rgba(6,6,8,.85)",
    "--ped-bg": ALU_PED, "--ped-bd": "rgba(255,255,255,.4)", "--ped-fg": "#111",
}, """
[data-th=bmw_g] #deco .d1{opacity:.7}
[data-th=bmw_g] #deco .a1{display:block;left:-20%;top:18%;width:60%;height:2px;background:linear-gradient(90deg,transparent,#ff5a48,transparent);filter:drop-shadow(0 0 6px #ff3020);animation:wt-laser 5s ease-in-out infinite}
[data-th=bmw_g] #deco .a2{display:block;left:-20%;top:78%;width:50%;height:2px;background:linear-gradient(90deg,transparent,#ffffff,transparent);opacity:.5;animation:wt-laser 7s ease-in-out 1.5s infinite}
""", '60%')

# ---------------- PORSCHE (Panamera özel)
WT("porsche", "porsche", "porsche", "color", {
    "--bg": "radial-gradient(60% 55% at 15% 0%,rgba(245,196,0,.10),transparent 65%),linear-gradient(170deg,#141416,#08080a)",
    "--deco1": "url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='200' height='200'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='1.2' numOctaves='2' stitchTiles='stitch'/%3E%3CfeColorMatrix values='0 0 0 0 .1 0 0 0 0 .1 0 0 0 0 .11 0 0 0 .5 0'/%3E%3C/filter%3E%3Crect width='200' height='200' filter='url(%23n)'/%3E%3C/svg%3E\") 0 0/200px",
    "--deco2": f"{carbon(.5, '#0b0b0d', '#151519', '#101013', '#131316', '#0d0d10', '#17171b')}",
    "--deco3": "linear-gradient(180deg,transparent calc(100% - 3px),#f5c400 calc(100% - 3px)),radial-gradient(ellipse at 30% 45%,transparent 45%,rgba(0,0,0,.7))",
    "--emblem": "none", "--em-op": "0", "--acc": "#f5c400", "--acc2": "#a87f00",
    "--disp": "'Porsche Next','Avenir Next','SF Pro Display','Segoe UI',sans-serif",
    "--c-bg": "linear-gradient(180deg,rgba(255,255,255,.07),rgba(255,255,255,0) 45%),linear-gradient(180deg,#1d1e21,#0b0b0d)", "--c-bd": "rgba(245,196,0,.38)", "--c-fg": "#f4f4f6",
    "--c-sh": "inset 0 1px 0 rgba(255,255,255,.12),inset 0 -2px 5px rgba(0,0,0,.6),0 10px 24px rgba(0,0,0,.6)",
    "--c-on": "linear-gradient(180deg,#ffd84a,#c99a00)", "--c-on-bd": "#fff2b8", "--glow": "rgba(245,196,0,.55)",
    "--tp-bg": "linear-gradient(180deg,#1d1e21,#0b0b0d)", "--tp-fg": "#fff", "--muted": "rgba(225,222,210,.7)", "--menu-bg": "rgba(8,8,10,.85)",
    "--ped-bg": ALU_PED, "--ped-bd": "rgba(245,196,0,.5)", "--ped-fg": "#111",
}, """
[data-th=porsche] #deco .d2{-webkit-mask:linear-gradient(180deg,#000 0 14%,transparent 15% 86%,#000 87%);mask:linear-gradient(180deg,#000 0 14%,transparent 15% 86%,#000 87%)}
[data-th=porsche] #deco .a1{display:block;left:0;right:0;top:14.5%;height:2px;background:linear-gradient(90deg,transparent,#ffd84a,transparent);background-size:30% 100%;background-repeat:no-repeat;animation:wt-run 4.2s linear infinite;filter:drop-shadow(0 0 5px #f5c400)}
""", '56%')

# ---------------- AUDI R8
WT("audi_r8", "audi_r8", "audi", "chrome", {
    "--bg": "radial-gradient(60% 55% at 85% 100%,rgba(208,16,30,.22),transparent 65%),linear-gradient(170deg,#111215,#060607)",
    "--deco1": f"{carbon(.5, '#0b0b0d', '#151519', '#101013', '#131316', '#0d0d10', '#17171b')}",
    "--deco2": f"{audi_sport()} 0 100%/auto 34% no-repeat",
    "--deco3": "linear-gradient(180deg,transparent calc(100% - 3px),#d0101e calc(100% - 3px)),radial-gradient(ellipse at 30% 45%,transparent 45%,rgba(0,0,0,.72))",
    "--emblem": "none", "--em-op": "0", "--acc": "#d0101e", "--acc2": "#5a060c",
    "--disp": "'Audi Type','Avenir Next','SF Pro Display','Segoe UI',sans-serif",
    "--c-bg": "linear-gradient(180deg,rgba(255,255,255,.08),rgba(255,255,255,0) 45%),linear-gradient(180deg,#1b1c20,#09090b)", "--c-bd": "rgba(208,16,30,.42)", "--c-fg": "#f2f3f5",
    "--c-sh": "inset 0 1px 0 rgba(255,255,255,.14),inset 0 -2px 5px rgba(0,0,0,.6),0 10px 24px rgba(0,0,0,.6)",
    "--c-on": "linear-gradient(180deg,#ff3343,#9a0a14)", "--c-on-bd": "#ffc0c5", "--glow": "rgba(208,16,30,.6)",
    "--tp-bg": "linear-gradient(180deg,#1b1c20,#09090b)", "--tp-fg": "#fff", "--muted": "rgba(220,215,215,.7)", "--menu-bg": "rgba(6,6,8,.85)",
    "--ped-bg": ALU_PED, "--ped-bd": "rgba(255,255,255,.4)", "--ped-fg": "#111",
}, """
[data-th=audi_r8] #deco .d1{opacity:.7}
[data-th=audi_r8] #deco .d2{opacity:.35}
[data-th=audi_r8] #deco .a1{display:block;inset:0;background:linear-gradient(100deg,transparent 0 42%,rgba(255,200,200,.08) 47%,rgba(255,230,230,.18) 50%,rgba(255,200,200,.08) 53%,transparent 58%);animation:tp-sweep 5.5s ease-in-out infinite}
""", '78%')

# ---------------- FERRARI
WT("ferrari", "ferrari", "ferrari", "color", {
    "--bg": "radial-gradient(60% 60% at 50% 120%,rgba(255,200,0,.12),transparent 70%),linear-gradient(170deg,#7a0710 0%,#4a0309 55%,#22020500 100%),#1a0204",
    "--deco1": f"{perforation('#000', .45, 7, 1.1)} 0 0/7px 7px",
    "--deco2": f"{carbon(.5, '#0b0b0d', '#151519', '#101013', '#131316', '#0d0d10', '#17171b')}",
    "--deco3": f"{tricolore(5)},radial-gradient(ellipse at 30% 45%,transparent 45%,rgba(20,0,2,.7))",
    "--emblem": "none", "--em-op": "0", "--acc": "#fff200", "--acc2": "#c8102e",
    "--disp": "'Ferrari Sans','Avenir Next','SF Pro Display','Segoe UI',sans-serif",
    "--c-bg": "linear-gradient(180deg,rgba(255,255,255,.08),rgba(255,255,255,0) 45%),linear-gradient(180deg,#1c1c1f,#09090b)", "--c-bd": "rgba(255,242,0,.35)", "--c-fg": "#f4f4f6",
    "--c-sh": "inset 0 1px 0 rgba(255,255,255,.12),inset 0 -2px 5px rgba(0,0,0,.6),0 10px 24px rgba(0,0,0,.6)",
    "--c-on": "linear-gradient(180deg,#ff2d3f,#9e0a18)", "--c-on-bd": "#fff59a", "--glow": "rgba(255,40,60,.6)",
    "--tp-bg": "linear-gradient(180deg,#1c1c1f,#09090b)", "--tp-fg": "#fff", "--muted": "rgba(255,225,225,.75)", "--menu-bg": "rgba(12,2,4,.85)",
    "--ped-bg": ALU_PED, "--ped-bd": "rgba(255,242,0,.45)", "--ped-fg": "#111",
}, """
[data-th=ferrari] #deco .d1{opacity:.5}
[data-th=ferrari] #deco .d2{-webkit-mask:linear-gradient(90deg,#000 0 7%,transparent 8% 92%,#000 93%);mask:linear-gradient(90deg,#000 0 7%,transparent 8% 92%,#000 93%)}
[data-th=ferrari] #deco .a1{display:block;inset:0;background:linear-gradient(100deg,transparent 0 42%,rgba(255,230,200,.08) 47%,rgba(255,240,220,.2) 50%,rgba(255,230,200,.08) 53%,transparent 58%);animation:tp-sweep 6s ease-in-out infinite}
""", '44%')
