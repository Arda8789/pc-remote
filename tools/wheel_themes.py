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
    """Premium uzun yol otobüsü sürücü yeri (yeniden).
    Yerleşim ekrana göre: direksiyon solda (merkez ≈ x 172, y 240) → gösterge kümesi tam direksiyonun ARKASINDA,
    kollar arasından görünür; üst orta boşlukta ön cam + HUD; sağ kenarda ayna ve kapı paneli; torpido kalın, yumuşak dokulu."""
    b = ("<defs>"
         "<linearGradient id='sky' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#101a36'/><stop offset='.45' stop-color='#2a3f73'/><stop offset='.8' stop-color='#6f86b8'/><stop offset='1' stop-color='#c7b6c8'/></linearGradient>"
         "<radialGradient id='sun' cx='.5' cy='.5' r='.5'><stop offset='0' stop-color='#ffe9c4' stop-opacity='.85'/><stop offset='.4' stop-color='#ffb27a' stop-opacity='.35'/><stop offset='1' stop-color='#ff8a5a' stop-opacity='0'/></radialGradient>"
         "<linearGradient id='hill' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#26305a'/><stop offset='1' stop-color='#151b36'/></linearGradient>"
         "<linearGradient id='dash' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#2e3138'/><stop offset='.06' stop-color='#1b1d22'/><stop offset='.5' stop-color='#111216'/><stop offset='1' stop-color='#08090b'/></linearGradient>"
         "<linearGradient id='lip' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#4a4e57'/><stop offset='1' stop-color='#1d1f24'/></linearGradient>"
         "<linearGradient id='glass' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#0f1a2c'/><stop offset='1' stop-color='#03060b'/></linearGradient>"
         "<linearGradient id='shine' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#fff' stop-opacity='.12'/><stop offset='.5' stop-color='#fff' stop-opacity='0'/></linearGradient>"
         "<linearGradient id='amb' x1='0' y1='0' x2='1' y2='0'><stop offset='0' stop-color='#5ab0ff' stop-opacity='0'/><stop offset='.15' stop-color='#5ab0ff'/><stop offset='.5' stop-color='#a8dcff'/><stop offset='.85' stop-color='#5ab0ff'/><stop offset='1' stop-color='#5ab0ff' stop-opacity='0'/></linearGradient>"
         "<pattern id='tex' width='3' height='3' patternUnits='userSpaceOnUse'><rect width='3' height='3' fill='#14161a'/><circle cx='1' cy='1' r='.5' fill='#1b1e23'/><circle cx='2.4' cy='2.2' r='.35' fill='#101114'/></pattern>"
         "<filter id='b2' x='-50%' y='-50%' width='200%' height='200%'><feGaussianBlur stdDeviation='2'/></filter>"
         "<filter id='b6' x='-30%' y='-300%' width='160%' height='700%'><feGaussianBlur stdDeviation='6'/></filter>"
         "</defs>")
    # ---- ön cam (üst %38): gece-alacakaranlık, ufuk ışığı, tepeler, uzak otoyol ışıkları
    b += "<rect width='800' height='160' fill='url(#sky)'/>"
    b += "<ellipse cx='470' cy='150' rx='160' ry='60' fill='url(#sun)'/>"
    b += "<path d='M0 128C80 108 150 118 230 100C300 86 360 112 430 104C510 94 570 84 650 102C710 114 760 106 800 112V160H0Z' fill='url(#hill)' opacity='.9'/>"
    b += "<path d='M0 146C120 136 240 142 360 134C480 128 600 140 800 136V160H0Z' fill='#0d1228'/>"
    for i, x in enumerate((330, 352, 378, 520, 548, 600, 690, 735)):
        c = '#ffe2a8' if i < 3 else '#ff6b6b' if i < 6 else '#cfe6ff'
        b += f"<circle cx='{x}' cy='{148 - (i % 2)}' r='1.2' fill='{c}'><animate attributeName='opacity' values='.35;1;.35' dur='{2.6 + i * .4:.1f}s' repeatCount='indefinite'/></circle>"
    b += "<rect width='800' height='160' fill='url(#shine)'/>"
    # ince yağmur izleri/yansıma çizgileri ve silecek park yeri
    b += "<path d='M380 20L470 150M520 10L600 140' stroke='#fff' stroke-opacity='.05' stroke-width='14' stroke-linecap='round'/>"
    # HUD: ön cama yansıyan hız ve navigasyon (Ortala ile vites göstergesinin altındaki boşlukta görünür)
    b += ("<g><rect x='356' y='94' width='132' height='18' rx='9' fill='#8fe3ff' opacity='.06'/>"
          "<text x='372' y='107' font-family='Arial' font-weight='700' font-size='12' fill='#bff0ff'>88</text>"
          "<text x='391' y='107' font-family='Arial' font-size='6.5' fill='#8fe3ff' letter-spacing='1'>KM/H</text>"
          "<path d='M432 107l5-6 5 6M437 101v9' stroke='#8fe3ff' stroke-width='1.5' fill='none' stroke-linecap='round'/>"
          "<text x='448' y='107' font-family='Arial' font-size='7' fill='#8fe3ff'>1.2 km</text>"
          "<animate attributeName='opacity' values='1;.7;1' dur='4s' repeatCount='indefinite'/></g>")
    # tavan bandı + A sütunları
    b += "<path d='M0 0H800V8C600 18 200 18 0 8Z' fill='#08090b'/>"
    b += "<path d='M0 0H34L16 168H0Z' fill='url(#lip)'/><path d='M800 0H766L784 168H800Z' fill='url(#lip)'/>"
    # sağ dikiz aynası kolu (kenarda görünür)
    b += "<rect x='772' y='36' width='26' height='52' rx='6' fill='#101114' stroke='#30343c'/><rect x='776' y='40' width='18' height='44' rx='4' fill='#273352'/><rect x='776' y='40' width='18' height='14' rx='4' fill='#fff' opacity='.08'/>"
    # ---- torpido (alt): kalın üst kenar, dikiş, ambiyans
    b += "<path d='M0 176C160 160 300 154 400 154C500 154 640 160 800 176V400H0Z' fill='url(#dash)'/>"
    b += "<path d='M0 176C160 160 300 154 400 154C500 154 640 160 800 176V196C640 180 500 174 400 174C300 174 160 180 0 196Z' fill='url(#tex)' opacity='.9'/>"
    b += "<path d='M0 176C160 160 300 154 400 154C500 154 640 160 800 176' fill='none' stroke='#5a5f69' stroke-width='1.2'/>"
    b += "<path d='M0 186C160 170 300 164 400 164C500 164 640 170 800 186' fill='none' stroke='#6a6f79' stroke-width='.8' stroke-dasharray='3 2.4' opacity='.7'/>"
    b += "<path d='M0 198C160 182 300 176 400 176C500 176 640 182 800 198' fill='none' stroke='url(#amb)' stroke-width='5' filter='url(#b6)' opacity='.9'><animate attributeName='opacity' values='.9;.55;.9' dur='5s' repeatCount='indefinite'/></path>"
    b += "<path d='M0 198C160 182 300 176 400 176C500 176 640 182 800 198' fill='none' stroke='url(#amb)' stroke-width='1.2'/>"
    # ---- gösterge kümesi: direksiyonun tam arkasında (kollar arasından görünür)
    b += "<path d='M64 196C100 186 244 186 280 196L276 292C240 304 104 304 68 292Z' fill='#08090b' stroke='#2a2e36' stroke-width='1.6'/>"
    b += "<path d='M74 200C110 192 234 192 270 200L268 230C232 222 112 222 76 230Z' fill='url(#shine)'/>"
    for cx, val, col, lab in ((116, .55, '#8fd0ff', 'km/h'), (228, .32, '#7dffb4', 'rpm')):
        b += f"<circle cx='{cx}' cy='248' r='36' fill='url(#glass)' stroke='#323a48' stroke-width='1.5'/>"
        for i in range(13):
            import math as _m
            a_ = _m.radians(150 + i * 20)
            r1, r2 = 31, (26 if i % 3 == 0 else 28.5)
            b += f"<line x1='{cx + r1 * _m.cos(a_):.1f}' y1='{248 + r1 * _m.sin(a_):.1f}' x2='{cx + r2 * _m.cos(a_):.1f}' y2='{248 + r2 * _m.sin(a_):.1f}' stroke='#cfe0f5' stroke-width='{1.4 if i % 3 == 0 else .7}' opacity='.85'/>"
        a1 = _m.radians(150 + 240 * val)
        b += (f"<path d='M{cx + 33 * _m.cos(_m.radians(150)):.1f} {248 + 33 * _m.sin(_m.radians(150)):.1f}A33 33 0 0 1 {cx + 33 * _m.cos(a1):.1f} {248 + 33 * _m.sin(a1):.1f}' fill='none' stroke='{col}' stroke-width='2.4' stroke-linecap='round' filter='url(#b2)'/>"
              f"<path d='M{cx + 33 * _m.cos(_m.radians(150)):.1f} {248 + 33 * _m.sin(_m.radians(150)):.1f}A33 33 0 0 1 {cx + 33 * _m.cos(a1):.1f} {248 + 33 * _m.sin(a1):.1f}' fill='none' stroke='{col}' stroke-width='1.6' stroke-linecap='round'/>"
              f"<g><line x1='{cx}' y1='248' x2='{cx + 27 * _m.cos(a1):.1f}' y2='{248 + 27 * _m.sin(a1):.1f}' stroke='#ff4a4a' stroke-width='1.8' stroke-linecap='round'/>"
              f"<animateTransform attributeName='transform' type='rotate' values='0 {cx} 248;3 {cx} 248;-2 {cx} 248;0 {cx} 248' dur='{4 + cx % 3}s' repeatCount='indefinite'/></g>"
              f"<circle cx='{cx}' cy='248' r='3.4' fill='#2a303a'/><text x='{cx}' y='268' font-family='Arial' font-size='6' fill='#8fa3c2' text-anchor='middle' letter-spacing='1'>{lab}</text>")
    b += "<rect x='152' y='214' width='40' height='64' rx='5' fill='url(#glass)' stroke='#2c3a4e'/><text x='172' y='240' font-family='Arial' font-weight='700' font-size='15' fill='#fff' text-anchor='middle'>D</text>"
    b += "<rect x='158' y='250' width='28' height='3' rx='1.5' fill='#2a3446'/><rect x='158' y='250' width='19' height='3' rx='1.5' fill='#5ab0ff'/><rect x='158' y='258' width='28' height='3' rx='1.5' fill='#2a3446'/><rect x='158' y='258' width='10' height='3' rx='1.5' fill='#ffb020'/>"
    b += "<circle cx='160' cy='270' r='2' fill='#2ee66b'/><circle cx='172' cy='270' r='2' fill='#2a3446'/><circle cx='184' cy='270' r='2' fill='#5ab0ff'/>"
    # ---- orta: ince cam multimedya (orta tuşların arkasında kenarları görünür)
    b += "<rect x='352' y='206' width='180' height='96' rx='10' fill='url(#glass)' stroke='#2b3340' stroke-width='1.4'/><rect x='352' y='206' width='180' height='40' rx='10' fill='url(#shine)'/>"
    b += "<path d='M362 290C392 262 420 256 450 240C480 224 500 222 522 214' stroke='#5ab0ff' stroke-width='2.4' fill='none' stroke-linecap='round'/>"
    # ---- sağ: kapı tarafı anahtar paneli (pedalların sağında kalan şerit) + havalandırma
    b += "<rect x='540' y='310' width='250' height='26' rx='13' fill='#0b0c0f' stroke='#272b32'/>"
    for k in range(9):
        x = 556 + k * 26
        b += f"<rect x='{x}' y='316' width='18' height='14' rx='4' fill='#16181c' stroke='#2b2f36' stroke-width='.7'/><rect x='{x + 5}' y='318' width='8' height='1.6' rx='.8' fill='{'#5ab0ff' if k in (2, 6) else '#30343c'}'/>"
    for vx in (300, 760):
        b += f"<rect x='{vx - 26}' y='214' width='52' height='18' rx='9' fill='#0a0b0d' stroke='#262a31'/>" + "".join(f"<rect x='{vx - 20}' y='{218 + k * 3.2:.1f}' width='40' height='1.2' rx='.6' fill='#30343c'/>" for k in range(4))
    # alt: koltuk / zemin geçişi
    b += "<path d='M0 352H800V400H0Z' fill='#060708'/><path d='M0 352H800' stroke='#22252b' stroke-width='1.2'/>"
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
        "tourismo": "rgba(80,160,255,.03)"}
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
    "--bg": "#0b0c0e",
    "--deco1": f"{coach_cockpit()} center bottom/cover no-repeat",
    "--deco2": "radial-gradient(70% 40% at 50% 100%,rgba(79,163,255,.10),transparent 70%)",
    "--deco3": "radial-gradient(ellipse at 40% 55%,transparent 55%,rgba(0,0,0,.55))",
    "--emblem": "none", "--em-op": "0", "--acc": "#4fa3ff", "--acc2": "#1d4f8f",
    "--disp": "'Avenir Next','SF Pro Display','Segoe UI',sans-serif",
    "--c-bg": "linear-gradient(180deg,rgba(255,255,255,.08),rgba(255,255,255,0) 50%),linear-gradient(180deg,#2a2c31,#141518)", "--c-bd": "rgba(140,160,190,.3)", "--c-fg": "#e6ebf2",
    "--c-sh": "inset 0 1px 0 rgba(255,255,255,.1),inset 0 -2px 5px rgba(0,0,0,.6),0 8px 20px rgba(0,0,0,.6)",
    "--c-on": "linear-gradient(180deg,#5fb0ff,#1d4f8f)", "--c-on-bd": "#cfe6ff", "--glow": "rgba(80,160,255,.55)",
    "--tp-bg": "linear-gradient(180deg,#2a2c31,#141518)", "--tp-fg": "#fff", "--muted": "rgba(200,210,225,.7)", "--menu-bg": "rgba(14,15,18,.85)",
    "--ped-bg": "repeating-linear-gradient(180deg,#1a1b1e 0 3px,#2a2c31 3px 8px)", "--ped-bd": "rgba(140,160,190,.3)",
}, """
[data-th=tourismo] #deco .a2{display:block;left:0;right:0;top:46%;height:2px;background:linear-gradient(90deg,transparent,rgba(80,160,255,.8),transparent);animation:tp-pulse 3s ease-in-out infinite}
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
