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
        out = OUT / (f.stem + ".webp")
        sq.save(out, "WEBP", quality=88, method=6)
        meta[f.stem] = {"cx": round(cx, 1), "cy": round(cy, 1), "R": round(R, 1), "bytes": out.stat().st_size}
        print(f"{f.stem:9s} merkez=({cx:.1f},{cy:.1f}) yarıçap={R:.1f}  → {out.name} {out.stat().st_size // 1024} KB")
    (OUT / "meta.json").write_text(json.dumps(meta, indent=1))


if __name__ == "__main__":
    sys.exit(main())
