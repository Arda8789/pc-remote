#!/usr/bin/env python3
"""Gemini ile çizilmiş direksiyon fotoğraflarını uygulamaya hazırlar.

1) Beyaz stüdyo arka planını (dış alan + kollar arasındaki boşluklar) şeffaf yapar; kenarları yumuşatır
   ve beyaz saçağı temizler (renk "beyazdan arındırılır").
2) Simitin dış kenarına daire oturtur (yalnızca üst yarı + yanlar: düz alt kenarlı direksiyonlarda da doğru)
   ve göbek merkezini görselin TAM ortasına alır; böylece direksiyon dönerken yalpalamaz.
3) Kare kırpar, 640 piksele indirir, şeffaf WebP olarak kaydeder.

Çalıştırma: python3 tools/process_wheels.py   (girdi: tools/wheel_src/*.webp → çıktı: tools/wheel_art/*.webp)
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parent
SRC, OUT = ROOT / "wheel_src", ROOT / "wheel_art"
SIZE = 640


def cutout(img: Image.Image) -> Image.Image:
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    mn, mx = a.min(axis=2), a.max(axis=2)
    whiteish = (mn > 232) & (mx - mn < 14)                 # neredeyse beyaz ve renksiz
    lab, n = ndimage.label(whiteish)
    sizes = ndimage.sum(whiteish, lab, range(1, n + 1))
    h, w = whiteish.shape
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    keep = np.zeros(n + 1, bool)
    objs = ndimage.find_objects(lab)
    g = a.mean(axis=2)
    for i, sz in enumerate(sizes, 1):
        if i in border or sz > h * w * 0.004:               # dış alan veya kollar arasındaki büyük boşluklar
            keep[i] = True
        elif sz > 900:                                      # küçük kapalı açıklıklar (alt kol yarığı vb.):
            ys, xs = objs[i - 1]                            # sıkı dolu ve saf beyaz olanlar boşluktur, krom parlaması değil
            fill = sz / ((ys.stop - ys.start) * (xs.stop - xs.start))
            if fill >= 0.4 and g[lab == i].mean() >= 251:
                keep[i] = True
    bg = keep[lab]
    bg = ndimage.binary_opening(bg, iterations=1)
    # yumuşak zemin gölgesi: arka plandan başlayıp açık gri, renksiz ve PÜRÜZSÜZ (dokusuz) piksellere doğru büyüt;
    # yalnızca alt yarıda (gölge direksiyonun altına düşer). Fırçalı alüminyum dokulu olduğu için korunur.
    g = a.mean(axis=2)
    local = ndimage.uniform_filter(g, 5)
    lstd = np.sqrt(np.maximum(ndimage.uniform_filter(g * g, 5) - local * local, 0))
    cand = (mn > 196) & (mx - mn < 12) & (lstd < 2.2)
    yy = np.arange(h)[:, None] * np.ones((1, w))
    cand &= yy > h * 0.55
    grown = ndimage.binary_propagation(bg, mask=cand | bg)
    bg = grown
    # yumuşak kenar: arka plana 3 px yakın piksellerde alfa = beyazlıktan uzaklık
    near = ndimage.binary_dilation(bg, iterations=3) & ~bg
    alpha = np.where(bg, 0.0, 1.0)
    soft = np.clip((250 - mn) / 70.0, 0, 1)
    alpha = np.where(near, np.minimum(1.0, soft + 0.08), alpha)
    alpha = ndimage.gaussian_filter(alpha, 0.6) * (~bg) + 0 * bg
    alpha = np.clip(alpha, 0, 1)
    # beyaz saçağı temizle: c = (c - (1-a)*255) / a
    am = np.maximum(alpha, 1e-3)[..., None]
    rgb = np.clip((a - (1 - am) * 255.0) / am, 0, 255)
    rgb = np.where(alpha[..., None] > 0.02, rgb, 0)
    out = np.dstack([rgb, alpha * 255]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def fit_center(rgba: Image.Image):
    """Simitin dış kenarına (üst yarı ve yanlar) en küçük kareler dairesi oturt."""
    al = np.asarray(rgba)[..., 3] > 128
    h, w = al.shape
    ys, xs = np.nonzero(al)
    cx0, cy0 = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    pts = []
    for deg in list(range(150, 391, 2)):                    # 150°..390° = sol yan → üst → sağ yan (ekran açısıyla)
        t = math.radians(deg)
        dx, dy = math.cos(t), -abs(math.sin(t)) if 180 <= deg <= 360 else -math.sin(t)
        dx, dy = math.cos(t), math.sin(t)
        if dy > 0.35:                                       # alt kısmı kullanma (düz alt kenar)
            continue
        r = max(w, h)
        while r > 5:
            x, y = int(cx0 + dx * r), int(cy0 + dy * r)
            if 0 <= x < w and 0 <= y < h and al[y, x]:
                pts.append((x, y)); break
            r -= 1
    P = np.array(pts, float)
    A = np.c_[2 * P[:, 0], 2 * P[:, 1], np.ones(len(P))]
    b = (P ** 2).sum(1)
    cx, cy, c = np.linalg.lstsq(A, b, rcond=None)[0]
    R = math.sqrt(c + cx * cx + cy * cy)
    return cx, cy, R


def tame(sq: Image.Image) -> Image.Image:
    """Sert speküler parlamaları bastır (dönerken ışık da döndüğü için yapay duruyordu) + moiré'ye karşı hafif yumuşatma."""
    arr = np.asarray(sq).astype(np.float32)
    rgb, al = arr[..., :3], arr[..., 3:]
    mx, mn = rgb.max(2), rgb.min(2)
    spec = (mx > 170) & (mx - mn < 28)                      # beyazımsı parlama (renkli deri/ahşap etkilenmez)
    k = np.where(spec, (170 + (mx - 170) * 0.42) / np.maximum(mx, 1), 1.0)[..., None]
    rgb = rgb * k
    # karbon örgüsü gibi çok ince desenler döndürülünce titreşir: çok hafif bulanıklaştır (önce alfa ile çarp)
    pre = rgb * (al / 255.0)
    pre = np.stack([ndimage.gaussian_filter(pre[..., i], 0.55) for i in range(3)], -1)
    a2 = ndimage.gaussian_filter(al[..., 0], 0.55)[..., None]
    rgb = np.where(a2 > 1, pre / np.maximum(a2 / 255.0, 1e-3), 0)
    out = np.dstack([np.clip(rgb, 0, 255), np.clip(a2, 0, 255)]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


HOLE_MAX = {"bmw_m": .12}   # bazı göbeklerde dış kenar daha belirgin: iç yuvayı seçmek için üst sınır


def hub_hole(sq: Image.Image, rmax=.17):
    """Göbekteki logo yuvasını bul: merkeze yakın, kenar gradyanı en güçlü daire (yarıçap 6-17%)."""
    g = np.asarray(sq.convert("L")).astype(np.float32)
    g = ndimage.gaussian_filter(g, 1.0)
    mag = np.hypot(ndimage.sobel(g, 0), ndimage.sobel(g, 1))
    n = g.shape[0]
    c0 = n / 2
    t = np.linspace(0, 2 * np.pi, 160, endpoint=False)
    ct, st = np.cos(t), np.sin(t)
    best = (-1, c0, c0, 0)
    for r in range(int(n * .06), int(n * rmax)):
        for dy in range(-22, 23, 2):
            for dx in range(-22, 23, 2):
                xs = np.clip((c0 + dx + r * ct).astype(int), 0, n - 1)
                ys = np.clip((c0 + dy + r * st).astype(int), 0, n - 1)
                v = mag[ys, xs]
                sc = v.mean() - 0.6 * v.std()               # tüm çevre boyunca tutarlı kenar
                if sc > best[0]:
                    best = (sc, c0 + dx, c0 + dy, r)
    sc, cx, cy, r = best
    # ince ayar (1 px)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            for dr in range(-2, 3):
                xs = np.clip((cx + dx + (r + dr) * ct).astype(int), 0, n - 1)
                ys = np.clip((cy + dy + (r + dr) * st).astype(int), 0, n - 1)
                v = mag[ys, xs]
                s2 = v.mean() - 0.6 * v.std()
                if s2 > sc:
                    sc, best = s2, (s2, cx + dx, cy + dy, r + dr)
    _, cx, cy, r = best
    return cx / n - .5, cy / n - .5, r / n


def main():
    OUT.mkdir(exist_ok=True)
    meta = {}
    for f in sorted(SRC.glob("*.*")):
        img = Image.open(f)
        rgba = cutout(img)
        cx, cy, R = fit_center(rgba)
        # simit dairesinin dışında kalan her şey (zemin gölgesi, kırıntı) silinir; kenar 2 px yumuşak
        arr = np.asarray(rgba).copy()
        yy, xx = np.mgrid[0:arr.shape[0], 0:arr.shape[1]]
        d = np.hypot(xx - cx, yy - cy)
        fade = np.clip((R + 2.5 - d) / 2.5, 0, 1)
        arr[..., 3] = (arr[..., 3] * fade).astype(np.uint8)
        rgba = Image.fromarray(arr, "RGBA")
        half = R * 1.035
        box = (round(cx - half), round(cy - half), round(cx + half), round(cy + half))
        sq = Image.new("RGBA", (box[2] - box[0], box[3] - box[1]), (0, 0, 0, 0))
        sq.paste(rgba.crop((max(0, box[0]), max(0, box[1]), min(rgba.width, box[2]), min(rgba.height, box[3]))),
                 (max(0, -box[0]), max(0, -box[1])))
        sq = sq.resize((SIZE, SIZE), Image.LANCZOS)
        sq = tame(sq)
        hx, hy, hr = hub_hole(sq, HOLE_MAX.get(f.stem, .17))
        # DÖNME MERKEZİ = LOGO MERKEZİ: görseli logo yuvası tam ortada kalacak şekilde genişlet (şeffaf pay).
        # CSS, genişleyen kutuyu aynı oranda büyütüp kaydırır → direksiyon ekranda yerinden oynamaz, yalnızca pivot değişir.
        k = 1 + 2 * max(abs(hx), abs(hy))
        big = round(SIZE * k)
        canvas = Image.new("RGBA", (big, big), (0, 0, 0, 0))
        canvas.paste(sq, (round(big / 2 - SIZE / 2 - hx * SIZE), round(big / 2 - SIZE / 2 - hy * SIZE)))
        sq = canvas.resize((SIZE, SIZE), Image.LANCZOS) if big != SIZE else canvas
        out = OUT / (f.stem + ".webp")
        sq.save(out, "WEBP", quality=88, method=6)
        meta[f.stem] = {"cx": round(cx, 1), "cy": round(cy, 1), "R": round(R, 1), "bytes": out.stat().st_size,
                        "hole": {"x": round(hx, 4), "y": round(hy, 4), "r": round(hr, 4)},
                        "anchor": {"ox": round(hx, 4), "oy": round(hy, 4), "k": round(k, 4), "r": round(hr / k, 4)}}
        print(f"{f.stem:9s} merkez=({cx:.1f},{cy:.1f}) yarıçap={R:.1f}  logo yuvası=({hx:+.3f},{hy:+.3f}) r={hr:.3f}  → {out.stat().st_size // 1024} KB")
    (OUT / "meta.json").write_text(json.dumps(meta, indent=1))


if __name__ == "__main__":
    sys.exit(main())
