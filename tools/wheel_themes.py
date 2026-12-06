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


def quilted(base='#e7dcc8', line='#b9a888', tile=34):
    """Maybach kapitone deri (elmas dikiş + delik)."""
    t = tile
    b = (f"<rect width='{t}' height='{t}' fill='{base}'/>"
         f"<path d='M0 {t / 2}L{t / 2} 0L{t} {t / 2}L{t / 2} {t}Z' fill='none' stroke='{line}' stroke-width='.8' stroke-dasharray='1.6 1.2'/>"
         f"<path d='M{t / 2} 0L{t / 2} {t}' stroke='#fff' stroke-opacity='0'/>"
         f"<circle cx='{t / 2}' cy='{t / 2}' r='.9' fill='{line}'/><circle cx='0' cy='0' r='.9' fill='{line}'/><circle cx='{t}' cy='{t}' r='.9' fill='{line}'/>"
         f"<circle cx='{t}' cy='0' r='.9' fill='{line}'/><circle cx='0' cy='{t}' r='.9' fill='{line}'/>")
    return U(_svgdoc(b, f"0 0 {t} {t}", "none"))


def walnut():
    """Ceviz kaplama: yatay uzamış damar dokusu."""
    return U(_svgdoc("<filter id='w' x='0' y='0' width='100%' height='100%'><feTurbulence type='fractalNoise' baseFrequency='.004 .09' numOctaves='3' seed='7'/>"
                     "<feColorMatrix values='0 0 0 .55 .12  0 0 0 .32 .05  0 0 0 .18 .02  0 0 0 0 1'/></filter><rect width='800' height='120' filter='url(#w)'/>"
                     "<rect width='800' height='120' fill='url(#g)'/><defs><linearGradient id='g' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#fff' stop-opacity='.28'/><stop offset='.4' stop-color='#fff' stop-opacity='0'/><stop offset='1' stop-color='#000' stop-opacity='.3'/></linearGradient></defs>",
                     "0 0 800 120", "none"))


def perforation(col='#000', op=.5, tile=7, r=1):
    return U(_svgdoc(f"<circle cx='{tile / 2}' cy='{tile / 2}' r='{r}' fill='{col}' fill-opacity='{op}'/><circle cx='0' cy='0' r='{r}' fill='{col}' fill-opacity='{op}'/><circle cx='{tile}' cy='0' r='{r}' fill='{col}' fill-opacity='{op}'/><circle cx='0' cy='{tile}' r='{r}' fill='{col}' fill-opacity='{op}'/><circle cx='{tile}' cy='{tile}' r='{r}' fill='{col}' fill-opacity='{op}'/>",
                     f"0 0 {tile} {tile}", "none"))


def bus_view():
    """Otobüs ön camından yol: gökyüzü, dağ silueti, perspektif yol; alt kısım koyu gösterge paneli."""
    b = ("<defs><linearGradient id='sk' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#6fa5d8'/><stop offset='.55' stop-color='#cfe3f2'/><stop offset='.56' stop-color='#7c8a6a'/><stop offset='1' stop-color='#4b5a44'/></linearGradient>"
         "<linearGradient id='rd' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#6a6e75'/><stop offset='1' stop-color='#2a2c30'/></linearGradient></defs>"
         "<rect width='800' height='240' fill='url(#sk)'/>"
         "<path d='M0 132C80 96 150 110 230 88C300 70 360 104 430 92C520 76 600 64 680 96C730 112 770 104 800 110V140H0Z' fill='#4d6b55' opacity='.8'/>"
         "<path d='M0 136C120 120 220 128 330 118C420 112 520 120 640 112C700 108 760 116 800 118V150H0Z' fill='#5e7a52'/>"
         "<path d='M330 134H470L800 240H0Z' fill='url(#rd)'/><path d='M398 134H402L430 240H370Z' fill='#e9e5d0' opacity='.25'/>"
         "<path d='M332 134L0 240M468 134L800 240' stroke='#e9e5d0' stroke-width='3' opacity='.55'/>")
    return U(_svgdoc(b, "0 0 800 240", "xMidYMin slice"))


def lane_dash():
    b = "".join(f"<rect x='396' y='{y}' width='8' height='{12 + y * .12:.0f}' fill='#f4f1e1' opacity='.75'/>" for y in range(0, 240, 40))
    return U(_svgdoc(b, "0 0 800 240", "none"))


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


# göbekteki düz alana göre logo boyutu (.wh-logo kutusunun yüzdesi; kutu = direksiyonun %28'i)
LOGO_SIZE = {"bmw_m": "60%", "bmw_g": "60%", "maybach": "56%", "porsche": "54%", "ferrari": "36%",
             "audi_r8": "70%", "gti": "58%", "rline": "58%", "tourismo": "50%"}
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
    else:
        v["--wh-art"] = U(_WH[wheel]())
    v["--wl-size"] = logo_size
    css = f"[data-th={name}] .wh-rot>svg{{display:none}}\n"
    if logo_mode == 'mono':      # renkli logoyu krom/siyah rozete çevir (VW)
        css += (f"body.pk-{logo_key}[data-th={name}] #wheelui.wl-theme .wh-logo{{background:var(--pk-{logo_key}) center/{logo_size} no-repeat;"
                f"filter:grayscale(1) brightness(1.25) contrast(1.15) drop-shadow(0 1px 2px rgba(0,0,0,.7))}}\n")
    elif logo_mode == 'chrome':
        css += (f"body.pk-{logo_key}[data-th={name}] #wheelui.wl-theme .wh-logo{{background:{CHROME_LOGO};-webkit-mask:var(--pk-{logo_key}) center/{logo_size} no-repeat;mask:var(--pk-{logo_key}) center/{logo_size} no-repeat;filter:drop-shadow(0 1px 1px rgba(0,0,0,.6))}}\n")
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
    "--deco1": f"{quilted()} 0 0/34px 34px",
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
[data-th=maybach] #deco .d1{opacity:.55;-webkit-mask:linear-gradient(180deg,#000 0 60%,transparent 62%);mask:linear-gradient(180deg,#000 0 60%,transparent 62%)}
[data-th=maybach] #deco .a1{display:block;left:0;right:0;top:calc(80% + 1px);height:3px;background:linear-gradient(90deg,transparent,#ffd0e6,transparent);background-size:30% 100%;background-repeat:no-repeat;animation:wt-run 6s ease-in-out infinite;filter:drop-shadow(0 0 6px #ff8ac0)}
[data-th=maybach] #deco .a2{display:block;inset:0;background:linear-gradient(105deg,transparent 40%,rgba(255,255,255,.25) 50%,transparent 60%);animation:tp-sweep 9s ease-in-out infinite}
[data-th=maybach] .wh-dot{box-shadow:none}
""", '62%')

# ---------------- MERCEDES TOURISMO (otobüs)
WT("tourismo", "tourismo", "mercedes", "chrome", {
    "--bg": "linear-gradient(180deg,#1a1c20 0 52%,#121316 52% 100%)",
    "--deco1": f"{bus_view()} center top/100% 52% no-repeat",
    "--deco2": "linear-gradient(180deg,transparent 0 51%,#2b2e34 51% 53%,#0d0e10 53%),repeating-linear-gradient(90deg,transparent 0 3px,rgba(255,255,255,.015) 3px 4px)",
    "--deco3": "radial-gradient(40% 18% at 50% 60%,rgba(80,160,255,.18),transparent 70%),radial-gradient(ellipse at 50% 30%,transparent 50%,rgba(0,0,0,.55))",
    "--emblem": "none", "--em-op": "0", "--acc": "#4fa3ff", "--acc2": "#1d4f8f",
    "--disp": "'Avenir Next','SF Pro Display','Segoe UI',sans-serif",
    "--c-bg": "linear-gradient(180deg,rgba(255,255,255,.08),rgba(255,255,255,0) 50%),linear-gradient(180deg,#2a2c31,#141518)", "--c-bd": "rgba(140,160,190,.3)", "--c-fg": "#e6ebf2",
    "--c-sh": "inset 0 1px 0 rgba(255,255,255,.1),inset 0 -2px 5px rgba(0,0,0,.6),0 8px 20px rgba(0,0,0,.6)",
    "--c-on": "linear-gradient(180deg,#5fb0ff,#1d4f8f)", "--c-on-bd": "#cfe6ff", "--glow": "rgba(80,160,255,.55)",
    "--tp-bg": "linear-gradient(180deg,#2a2c31,#141518)", "--tp-fg": "#fff", "--muted": "rgba(200,210,225,.7)", "--menu-bg": "rgba(14,15,18,.85)",
    "--ped-bg": "repeating-linear-gradient(180deg,#1a1b1e 0 3px,#2a2c31 3px 8px)", "--ped-bd": "rgba(140,160,190,.3)",
}, """
[data-th=tourismo] #deco .a1{display:block;left:0;right:0;top:0;height:52%;background:""" + lane_dash() + """ center top/100% 100% no-repeat;animation:wt-lane .9s linear infinite;-webkit-mask:linear-gradient(180deg,transparent 52%,#000 60%);mask:linear-gradient(180deg,transparent 52%,#000 60%)}
[data-th=tourismo] #deco .a2{display:block;left:0;right:0;top:52%;height:2px;background:linear-gradient(90deg,transparent,rgba(80,160,255,.8),transparent);animation:tp-pulse 3s ease-in-out infinite}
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
