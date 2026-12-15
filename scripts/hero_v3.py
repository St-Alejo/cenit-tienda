"""Hero v3: bucle que gira el iPhone 17 Pro y cambia de color en el perfil.

Usa los clips de assets/v3/clips/iphone-{naranja,azul,plata}.mp4 (0–3,75 s: frente → perfil →
espalda en 3/4). Cada color empieza donde termina el anterior, en el perfil, que es el único
encuadre donde el cambio no se nota:

  naranja 3/4→perfil · azul perfil→espalda→perfil · plata perfil→3/4→perfil · naranja perfil→3/4

Los cambios son cortes secos en el fotograma exacto de canto: nunca hay dos teléfonos a la vez.

El último fotograma es el primero, así el bucle no salta. Saca public/video/hero{,-p}.{webm,mp4}
y el póster public/img/hero{,-p}.webp (primer fotograma, imagen LCP).

  python scripts/hero_v3.py [--medir]
"""
import argparse
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clip_frames import hex_rgb, procesar  # noqa: E402
from quitar_ovalo import quitar_seguido  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
FONDO = "0A0A0B"
HASTA = 3.75
# Entre ~0,4 y 1,4 s Kling vela la pantalla y el frente y el canto se ven superpuestos: el bucle
# arranca en el 3/4 limpio (fotograma 36, 1,5 s) y nunca pasa por ese tramo.
INICIO = 36
FPS = 24
COLORES = ("naranja", "azul", "plata")
VARIANTES = {"l": ("", 1600, 900, "1300k"), "p": ("-p", 720, 1280, "900k")}


def extraer(color, tmp):
    d = Path(tmp) / color
    d.mkdir()
    clip = RAIZ / "assets" / "v3" / "clips" / f"iphone-{color}.mp4"
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", str(clip), "-t", str(HASTA),
                           "-vf", f"fps={FPS},scale=1920:1080", str(d / "%04d.png")])
    meta = hex_rgb(FONDO)
    pngs = sorted(d.glob("*.png"))
    with ThreadPoolExecutor(8) as ex:
        return list(ex.map(lambda p: procesar(p, meta, 6), pngs))


def caja(im):
    """Caja del producto: columnas y filas que se separan del fondo."""
    a = np.asarray(im, dtype=np.int16)
    m = np.abs(a - hex_rgb(FONDO).astype(np.int16)).max(axis=2) > 18
    xs, ys = np.where(m.any(axis=0))[0], np.where(m.any(axis=1))[0]
    return xs[0], ys[0], xs[-1], ys[-1]


def perfil(ims):
    """Índice del fotograma más estrecho (el teléfono de canto) en la mitad central del giro."""
    anchos = [caja(im)[2] - caja(im)[0] for im in ims]
    a, b = len(ims) // 5, len(ims) * 4 // 5
    return a + int(np.argmin(anchos[a:b])), anchos


def alinear(ims, dx, dy):
    if not dx and not dy:
        return ims
    fondo = tuple(int(v) for v in hex_rgb(FONDO))
    out = []
    for im in ims:
        base = Image.new("RGB", im.size, fondo)
        base.paste(im, (dx, dy))
        out.append(base)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--medir", action="store_true")
    args = ap.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        clips = {c: extraer(c, tmp) for c in COLORES}
        perf, centro = {}, {}
        for c, ims in clips.items():
            i, anchos = perfil(ims)
            x0, y0, x1, y1 = caja(ims[i])
            perf[c], centro[c] = i, ((x0 + x1) / 2, (y0 + y1) / 2)
            print(f"{c}: perfil en {i}/{len(ims)} ({i / FPS:.2f} s), caja {x0},{y0}-{x1},{y1}, "
                  f"ancho frente {anchos[0]}, perfil {anchos[i]}")
        if args.medir:
            return
        # Todos los clips se mueven para que el teléfono de canto caiga en el mismo punto que el naranja.
        ref = centro["naranja"]
        for c in COLORES:
            dx, dy = round(ref[0] - centro[c][0]), round(ref[1] - centro[c][1])
            clips[c] = alinear(clips[c], dx, dy)
        n, a, p = clips["naranja"], clips["azul"], clips["plata"]
        pn, pa, pp = perf["naranja"], perf["azul"], perf["plata"]
        i0 = INICIO
        seq = (n[i0:pn] + a[pa:] + a[pa:-1][::-1][:-1] + p[pp:i0 - 1:-1] + p[i0 + 1:pp] + n[pn:i0:-1])
        print(f"bucle: {len(seq)} fotogramas, {len(seq) / FPS:.1f} s")
        # La IA dibujó una pieza ovalada en el canto del botón de acción y el volumen: fuera.
        seq, tocados, _ = quitar_seguido(seq)
        print(f"pieza ovalada quitada en {len(tocados)} fotogramas")
        out = Path(tmp) / "hero"
        out.mkdir()
        for k, im in enumerate(seq):
            im.save(out / f"{k:04d}.png")
        for v, (suf, w, h, tasa) in VARIANTES.items():
            if v == "l":
                # El titular va a la izquierda: el teléfono se corre hasta x ≈ 0,72, como en la v2.
                dx = round(0.725 * 1920 - centro["naranja"][0])
                vf = (f"crop={1920 - dx}:1080:0:0,pad=1920:1080:{dx}:0:color=0x{FONDO},"
                      f"scale={w}:{h}:flags=lanczos,format=yuv420p")
            else:
                # Vertical: teléfono de ~720 px de alto, centrado y en el tercio superior (el texto va abajo).
                k = 720 / 807
                sw, sh = round(1920 * k), round(1080 * k)
                ox = round(centro["naranja"][0] * k - w / 2)
                oy = round(centro["naranja"][1] * k - 0.31 * h)
                vf = (f"scale={sw}:{sh}:flags=lanczos,pad={sw + 1000}:{sh + 1000}:500:500:color=0x{FONDO},"
                      f"crop={w}:{h}:{500 + ox}:{500 + oy},format=yuv420p")
            entrada = ["-framerate", str(FPS), "-i", str(out / "%04d.png")]
            salida = RAIZ / "public" / "video" / f"hero{suf}"
            ff = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
            subprocess.check_call(ff + entrada + ["-vf", vf, "-c:v", "libvpx-vp9", "-b:v", tasa, "-row-mt", "1",
                                                  "-deadline", "good", "-cpu-used", "2", "-an", f"{salida}.webm"])
            subprocess.check_call(ff + entrada + ["-vf", vf, "-c:v", "libx264", "-profile:v", "high", "-preset", "slow",
                                                  "-crf", "24", "-maxrate", tasa, "-bufsize", "3M",
                                                  "-movflags", "+faststart", "-an", f"{salida}.mp4"])
            subprocess.check_call(ff + ["-i", str(out / "0000.png"), "-vf", vf.replace(",format=yuv420p", ""),
                                        "-frames:v", "1", "-quality", "80",
                                        str(RAIZ / "public" / "img" / f"hero{suf}.webp")])
            for ext in ("webm", "mp4"):
                print(f"hero{suf}.{ext}: {Path(f'{salida}.{ext}').stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
