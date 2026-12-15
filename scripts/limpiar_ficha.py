"""Vacía (con el color de fondo de la tienda) zonas de una ficha que no son producto: cables y
soportes de exhibición que quedaron tras el recorte. Nunca toca píxeles del producto: cada zona se
dibuja a mano sobre la ficha revisada.
Uso: python scripts/limpiar_ficha.py ficha.webp "x0,y0 x1,y1 x2,y2 ..." ["..."]  (píxeles de la ficha)
"""
import sys
from PIL import Image, ImageDraw
FONDO = (236, 235, 231)
im = Image.open(sys.argv[1]).convert("RGB")
d = ImageDraw.Draw(im)
for poli in sys.argv[2:]:
    pts = [tuple(map(float, p.split(","))) for p in poli.split()]
    if len(pts) == 2:
        d.rectangle(pts, fill=FONDO)
    else:
        d.polygon(pts, fill=FONDO)
im.save(sys.argv[1], "WEBP", quality=86, method=6)
