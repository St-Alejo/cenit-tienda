"""Compone las fotos de catálogo sobre el fondo de la tarjeta y las exporta a WebP.

    python scripts/fichas_fondo.py <entrada.png|jpg> <nombre> [--hex ECEBE7] [--ancho 1000]

PNG con alfa (renders de Blender) → se compone sobre el color. JPG/PNG opaco (imágenes generadas)
→ se recorta a 4:5 centrado y se reescala. Sale public/img/productos/<nombre>.webp.
"""
import os
import sys

from PIL import Image

entrada, nombre = sys.argv[1], sys.argv[2]
hexa = sys.argv[sys.argv.index("--hex") + 1] if "--hex" in sys.argv else "ECEBE7"
ancho = int(sys.argv[sys.argv.index("--ancho") + 1]) if "--ancho" in sys.argv else 1000
fondo = tuple(int(hexa[i:i + 2], 16) for i in (0, 2, 4))

im = Image.open(entrada)
if im.mode in ("RGBA", "LA") or "transparency" in im.info:
    im = im.convert("RGBA")
    base = Image.new("RGBA", im.size, fondo + (255,))
    base.alpha_composite(im)
    im = base.convert("RGB")
else:
    im = im.convert("RGB")
# A 4:5: si sobra ancho se rellena arriba y abajo con el color de estudio de la propia imagen
# (mediana de la fila superior), para no cortar productos horizontales como un portátil.
w, h = im.size
if w / h > 0.8:
    fila = sorted(im.crop((0, 0, w, 4)).getdata())
    color = fila[len(fila) // 2]
    nh = round(w / 0.8)
    lienzo = Image.new("RGB", (w, nh), color)
    lienzo.paste(im, (0, (nh - h) // 2))
    im = lienzo
else:
    nh = round(w / 0.8)
    im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
im = im.resize((ancho, round(ancho / 0.8)), Image.LANCZOS)
raiz = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
salida = os.path.join(raiz, "public", "img", "productos", f"{nombre}.webp")
os.makedirs(os.path.dirname(salida), exist_ok=True)
im.save(salida, quality=82, method=6)
print(salida, os.path.getsize(salida) // 1024, "KB")
