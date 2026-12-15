"""Codifica el clip del hero desde los PNG con transparencia de assets/render/hero/{l,p}.

Compone cada fotograma sobre el fondo de la sección (#0A0A0B) con ffmpeg y saca:
  public/video/hero{,-p}.webm  (VP9)
  public/video/hero{,-p}.mp4   (H.264, faststart)
  public/img/hero{,-p}.webp    (póster = primer fotograma, imagen LCP)

  python scripts/video_hero.py
"""
import os
import subprocess

from PIL import Image

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FONDO = (10, 10, 11)
VARIANTES = {"l": ("", 1600, 900, "1900k"), "p": ("-p", 720, 1280, "1100k")}


def ff(*args):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args], check=True)


def main():
    os.makedirs(os.path.join(RAIZ, "public", "video"), exist_ok=True)
    for v, (suf, w, h, tasa) in VARIANTES.items():
        carpeta = os.path.join(RAIZ, "assets", "render", "hero", v)
        entrada = ["-framerate", "24", "-start_number", "0", "-i", os.path.join(carpeta, "%04d.png")]
        fondo = ["-f", "lavfi", "-i", f"color=c=0x0A0A0B:s={w}x{h}:r=24"]
        filtro = ["-filter_complex", "[1][0]overlay=shortest=1,format=yuv420p"]
        salida = os.path.join(RAIZ, "public", "video", f"hero{suf}")
        ff(*entrada, *fondo, *filtro, "-c:v", "libvpx-vp9", "-b:v", tasa, "-row-mt", "1",
           "-deadline", "good", "-cpu-used", "2", "-an", f"{salida}.webm")
        ff(*entrada, *fondo, *filtro, "-c:v", "libx264", "-profile:v", "high", "-preset", "slow",
           "-crf", "23", "-maxrate", tasa, "-bufsize", "4M", "-movflags", "+faststart", "-an", f"{salida}.mp4")
        primero = Image.open(os.path.join(carpeta, "0000.png")).convert("RGBA")
        lienzo = Image.new("RGBA", primero.size, (*FONDO, 255))
        lienzo.alpha_composite(primero)
        lienzo.convert("RGB").save(os.path.join(RAIZ, "public", "img", f"hero{suf}.webp"), quality=80, method=6)
        for ext in ("webm", "mp4"):
            print(f"hero{suf}.{ext}: {os.path.getsize(f'{salida}.{ext}') / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
