"""Clip de video (Kling) o carpeta de PNG → fotogramas WebP para ScrollSecuencia.

  python scripts/clip_frames.py assets/v3/clips/iphone-naranja.mp4 0A0A0B --salida iphone-naranja
         [--n 150] [--desde 0] [--hasta 5] [--invertir] [--q 74] [--qp 70] [--ancho-p 0.375]

1. Extrae `n` fotogramas repartidos entre `desde` y `hasta` (segundos) con ffmpeg.
2. Corrige el fondo: estima el color del borde de cada fotograma y lo lleva al color de la
   sección con una curva por canal que deja fijo el extremo opuesto (negro o blanco), así el
   producto no cambia de tono. Después funde un margen suave hacia el color exacto para que el
   lienzo empalme con la sección sin costuras.
3. Escribe l/ (1600×900) y p/ (720×1080, recorte central de `ancho-p` del ancho original),
   poster, final y manifest.json, igual que scripts/frames.py.
"""
import argparse
import json
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
PRESUPUESTO = {"l": 10 * 1024 * 1024, "p": 5 * 1024 * 1024}
MEDIDAS = {"l": (1600, 900), "p": (720, 1080)}


def hex_rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32)


def borde(a, m=0.04):
    h, w, _ = a.shape
    dy, dx = max(2, int(h * m)), max(2, int(w * m))
    pix = np.concatenate([a[:dy].reshape(-1, 3), a[-dy:].reshape(-1, 3), a[:, :dx].reshape(-1, 3), a[:, -dx:].reshape(-1, 3)])
    return np.median(pix, axis=0)


def corregir(a, bg, meta):
    """Curva por canal: bg → meta; ganancia si el fondo es claro; si es oscuro, 0 fijo."""
    a = a.astype(np.float32)
    out = np.empty_like(a)
    claro = meta.mean() > 127
    for c in range(3):
        b, t = float(bg[c]), float(meta[c])
        if claro:
            # Ganancia por canal (anclada en 0): conserva el contraste de los objetos blancos y no
            # tiñe las sombras, a diferencia de una curva anclada en 255.
            out[..., c] = a[..., c] * (t / max(1.0, b))
        else:
            k = t / max(1.0, b)
            # Bajo el fondo escala lineal; sobre él, empalme suave hasta 255 fijo.
            x = a[..., c]
            alto = t + (x - b) * (255 - t) / max(1.0, 255 - b)
            # Con fondo casi negro (p. ej. 0) escalar multiplicaría el ruido del video: se desplaza.
            bajo = t - (b - x) if b < 8 else x * k
            out[..., c] = np.where(x <= b, bajo, alto)
    return np.clip(out, 0, 255)


def mascara_margen(h, w, m=0.035):
    """1 en el centro, 0 en el borde, rampa suave de ancho m."""
    y = np.minimum(np.arange(h), np.arange(h)[::-1]) / (h * m)
    x = np.minimum(np.arange(w), np.arange(w)[::-1]) / (w * m)
    yy, xx = np.clip(y, 0, 1)[:, None], np.clip(x, 0, 1)[None, :]
    r = np.minimum(yy, xx)
    return (r * r * (3 - 2 * r))[..., None]


def procesar(png, meta, umbral):
    a = np.asarray(Image.open(png).convert("RGB"), dtype=np.float32)
    bg = borde(a)
    a = corregir(a, bg, meta)
    # Lo que ya es casi fondo pasa a fondo exacto (quita ruido y bandas del video).
    d = np.abs(a - meta).max(axis=2, keepdims=True)
    t = np.clip((d - umbral) / umbral, 0, 1)
    a = meta + (a - meta) * t
    mk = mascara_margen(*a.shape[:2])
    a = meta + (a - meta) * mk
    return Image.fromarray(a.round().astype(np.uint8))


def acercar(im, n, factor, cx, cy):
    """n fotogramas que se acercan con suavidad (ease in-out) desde el encuadre completo."""
    w, h = im.size
    out = []
    for i in range(1, n + 1):
        t = i / n
        e = t * t * (3 - 2 * t)
        f = 1 + (factor - 1) * e
        x = w * (0.5 + (cx - 0.5) * e)
        y = h * (0.5 + (cy - 0.5) * e)
        cw, ch = w / f, h / f
        x0 = min(max(x - cw / 2, 0), w - cw)
        y0 = min(max(y - ch / 2, 0), h - ch)
        out.append(im.resize((w, h), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch)))
    return out


def guardar(im, destino, v, calidad, ancho_p):
    w, h = im.size
    if v == "p":
        cw = int(w * ancho_p)
        caja = ((w - cw) // 2, 0, (w - cw) // 2 + cw, h)
        im = im.crop(caja)
        # Lienzo 2:3 con el recorte centrado; el sobrante se rellena del color de fondo.
        tw, th = MEDIDAS["p"]
        esc = min(tw / im.width, th / im.height)
        im2 = im.resize((round(im.width * esc), round(im.height * esc)), Image.LANCZOS)
        base = Image.new("RGB", (tw, th), im.getpixel((2, 2)))
        base.paste(im2, ((tw - im2.width) // 2, (th - im2.height) // 2))
        im = base
    else:
        im = im.resize(MEDIDAS["l"], Image.LANCZOS)
    im.save(destino, "WEBP", quality=calidad, method=6)
    return destino.stat().st_size


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clip")
    ap.add_argument("fondo")
    ap.add_argument("--salida", required=True)
    ap.add_argument("--n", type=int, default=150)
    ap.add_argument("--desde", type=float, default=0)
    ap.add_argument("--hasta", type=float)
    ap.add_argument("--invertir", action="store_true")
    ap.add_argument("--q", type=int, default=74)
    ap.add_argument("--qp", type=int, default=70)
    ap.add_argument("--ancho-p", type=float, default=0.375)
    ap.add_argument("--umbral", type=float, default=6)
    ap.add_argument("--zoom-extra", type=int, default=0, help="fotogramas extra de acercamiento sobre el último")
    ap.add_argument("--zoom-factor", type=float, default=1.6)
    ap.add_argument("--zoom-centro", default="0.5,0.3", help="x,y normalizados del punto al que se acerca")
    ap.add_argument("--solo", help="procesa solo este índice de fotograma (prueba) y lo guarda en la raíz de salida")
    a = ap.parse_args()
    meta = hex_rgb(a.fondo)
    salida = RAIZ / "public" / "seq" / a.salida
    with tempfile.TemporaryDirectory() as tmp:
        if Path(a.clip).is_dir():
            # Carpeta de PNG ya compuestos (p. ej. scripts/watch_correas.py): se usan tal cual.
            pngs = sorted(Path(a.clip).glob("*.png"))
        else:
            dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.clip]).strip())
            hasta = min(a.hasta or dur, dur)
            fps = a.n / (hasta - a.desde)
            subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-ss", str(a.desde), "-to", str(hasta), "-i", a.clip,
                                   "-vf", f"fps={fps:.5f}", "-frames:v", str(a.n), f"{tmp}/%04d.png"])
            pngs = sorted(Path(tmp).glob("*.png"))
        if a.invertir:
            pngs = pngs[::-1]
        if a.solo is not None:
            i = int(a.solo)
            salida.mkdir(parents=True, exist_ok=True)
            procesar(pngs[i], meta, a.umbral).save(salida / f"_prueba-{i:04d}.png")
            print("prueba", salida / f"_prueba-{i:04d}.png")
            return
        with ThreadPoolExecutor(8) as ex:
            ims = list(ex.map(lambda p: procesar(p, meta, a.umbral), pngs))
    if a.zoom_extra:
        cx, cy = (float(v) for v in a.zoom_centro.split(","))
        ims += acercar(ims[-1], a.zoom_extra, a.zoom_factor, cx, cy)
    manifest = {"pattern": "{dir}/%04d.webp", "start": 1, "fondo": f"#{a.fondo.lstrip('#').upper()}"}
    for v, q in (("l", a.q), ("p", a.qp)):
        d = salida / v
        d.mkdir(parents=True, exist_ok=True)
        for viejo in d.glob("*.webp"):
            viejo.unlink()
        with ThreadPoolExecutor(8) as ex:
            tam = list(ex.map(lambda t: guardar(t[1], d / f"{t[0] + 1:04d}.webp", v, q, a.ancho_p), enumerate(ims)))
        sufijo = "" if v == "l" else "-p"
        guardar(ims[0], salida / f"poster{sufijo}.webp", v, 80, a.ancho_p)
        guardar(ims[-1], salida / f"final{sufijo}.webp", v, 80, a.ancho_p)
        w, h = MEDIDAS[v]
        manifest[v] = {"dir": v, "total": len(ims), "ancho": w, "alto": h}
        total = sum(tam)
        aviso = "  ⚠ SOBRE PRESUPUESTO" if total > PRESUPUESTO[v] else ""
        print(f"[{v}] {len(ims)} fotogramas · {total / 1048576:.2f} MB · q{q}{aviso}")
    manifest["total"] = len(ims)
    (salida / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
