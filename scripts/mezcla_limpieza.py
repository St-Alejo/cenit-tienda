"""Devuelve a la versión limpiada por IA de una foto real (sin mano, dedos ni etiqueta de seguridad)
los colores de la foto original.

La IA rehace la imagen entera y mueve un poco los colores. Mezclar por zonas deja parches (el
sombreado local de la IA no casa con el de la foto), así que se conserva la imagen limpia entera y se
corrige su color con una recta por canal, ajustada en las zonas del teléfono donde ambas coinciden.

Uso: python scripts/mezcla_limpieza.py <original> <limpio> <salida.png> [--umbral 38] [--mascara zonas.png]
"""
import argparse
import numpy as np
from PIL import Image, ImageFilter, ImageOps
from scipy import ndimage

ap = argparse.ArgumentParser()
ap.add_argument("orig"); ap.add_argument("limpio"); ap.add_argument("salida")
ap.add_argument("--umbral", type=float, default=38)
ap.add_argument("--mascara", default=None)
a = ap.parse_args()

limpio = Image.open(a.limpio).convert("RGB")
orig = ImageOps.exif_transpose(Image.open(a.orig)).convert("RGB")
ancho = min(orig.width, 2400)
alto = round(ancho * limpio.height / limpio.width)
o = np.asarray(orig.resize((ancho, alto), Image.LANCZOS)).astype(np.float32)
l = np.asarray(limpio.resize((ancho, alto), Image.LANCZOS)).astype(np.float32)

# Diferencia sobre versiones suavizadas (el reescalado de la IA difiere en el grano fino).
suave = lambda x: ndimage.gaussian_filter(x, (3, 3, 0))
d = np.abs(suave(o) - suave(l)).max(axis=2)
iguales = d < a.umbral
iguales = ndimage.binary_opening(iguales, iterations=3)
# Corrección de color de la IA: recta por canal ajustada en las zonas donde ambas coinciden.
for c in range(3):
    m, b = np.polyfit(l[..., c][iguales][::37], o[..., c][iguales][::37], 1)
    l[..., c] = l[..., c] * m + b
Image.fromarray(l.clip(0, 255).astype(np.uint8)).save(a.salida)
if a.mascara: Image.fromarray((iguales * 255).astype(np.uint8)).save(a.mascara)
print(a.salida, (ancho, alto), f"zonas de ajuste: {iguales.mean() * 100:.1f} % de la imagen")
