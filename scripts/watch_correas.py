"""Secuencia del Apple Watch: la caja queda fija y la correa vieja sale y la nueva entra deslizándose.

  python scripts/watch_correas.py assets/v3/fotos assets/v3/watch-png [--n 160]

Toma watch-negra.png, watch-tejida.png y watch-milanesa.png (mismo encuadre, solo cambia la
correa). El cuerpo del reloj sale siempre de la primera foto; de las otras solo se toma la correa.
Los tramos siguen a SeccionWatch.tsx: negra hasta 0,3, tejida hasta 0,72, milanesa al final.
Encima corre un acercamiento muy lento para que el reloj no se vea como foto fija.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ORIGEN, DESTINO = Path(sys.argv[1]), Path(sys.argv[2])
N = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 160
CAMBIOS = [(0.30, 0.11), (0.72, 0.11)]  # (centro, duración) de cada cambio, en fracción del recorrido
ZOOM = (1.0, 1.07)

fotos = [np.asarray(Image.open(ORIGEN / f"watch-{n}.png").convert("RGB")).astype(np.float32)
         for n in ("negra", "tejida", "milanesa")]
H, W, _ = fotos[0].shape
fondo = np.median(np.concatenate([fotos[0][:20].reshape(-1, 3), fotos[0][-20:].reshape(-1, 3)]), axis=0)

# Filas de la caja: donde lo que no es fondo es bastante más ancho que la correa.
dif = np.abs(fotos[0] - fondo).max(axis=2) > 18
ancho = dif.sum(axis=1)
correa = np.median(ancho[: H // 8])
filas = np.where(ancho > correa * 1.35)[0]
ct, cb = filas.min(), filas.max()
print(f"caja: filas {ct}-{cb}, correa ~{correa:.0f} px")
caja = np.zeros((H, 1), np.float32)
caja[ct + 6: cb - 6] = 1
# Borde suave de la caja (12 px).
k = 12
for i in range(k):
    caja[ct + 6 - k + i] = max(caja[ct + 6 - k + i], i / k)
    caja[cb - 6 + k - i] = max(caja[cb - 6 + k - i], i / k)


def suave(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def capa(foto):
    """Correa de una foto como capa con alfa (todo lo que no es fondo, fuera de la caja)."""
    a = np.clip((np.abs(foto - fondo).max(axis=2, keepdims=True) - 5) / 18, 0, 1)
    fuera = np.ones((H, 1, 1), np.float32)
    fuera[ct - 4: cb + 5] = 0  # la caja nunca forma parte de la correa
    return foto, a * fuera


capas = [capa(f) for f in fotos]
MITAD = (ct + cb) / 2
SALIDA = max(ct, H - cb) + 40  # cuánto se desplaza una correa para salir del cuadro


def desplazar(c, dy_arriba, dy_abajo):
    """Corre la mitad de arriba dy_arriba px hacia arriba y la de abajo dy_abajo px hacia abajo."""
    foto, a = c
    out_f = np.empty_like(foto)
    out_a = np.zeros_like(a)
    out_f[:] = fondo
    m = int(MITAD)
    da, db = int(round(dy_arriba)), int(round(dy_abajo))
    # arriba: la fila y toma la fila y + da
    if da < m:
        out_f[: m - da] = foto[da:m]
        out_a[: m - da] = a[da:m]
    if db < H - m:
        out_f[m + db:] = foto[m: H - db]
        out_a[m + db:] = a[m: H - db]
    return out_f, out_a


def correa_mezcla(f):
    """Composición para la fracción f: la correa vieja sale, la nueva entra por el mismo canal."""
    actual = 0
    p = 0.0
    for j, (c, d) in enumerate(CAMBIOS):
        q = (f - (c - d / 2)) / d
        if q >= 1:
            actual = j + 1
        elif q > 0:
            actual, p = j, q
            break
    img = np.empty_like(fotos[0])
    img[:] = fondo
    if p == 0:
        f_, a_ = capas[actual]
        img = img * (1 - a_) + f_ * a_
    else:
        sale = suave(p / 0.55) * SALIDA
        entra = (1 - suave((p - 0.45) / 0.55)) * SALIDA
        for idx, desp in ((actual, sale), (actual + 1, entra)):
            f_, a_ = desplazar(capas[idx], desp, desp)
            img = img * (1 - a_) + f_ * a_
    c3 = caja[..., None]
    return img * (1 - c3) + fotos[0] * c3


DESTINO.mkdir(parents=True, exist_ok=True)
for viejo in DESTINO.glob("*.png"):
    viejo.unlink()
for i in range(N):
    f = i / (N - 1)
    im = Image.fromarray(np.clip(correa_mezcla(f), 0, 255).astype(np.uint8))
    z = ZOOM[0] + (ZOOM[1] - ZOOM[0]) * f
    cw, ch = W / z, H / z
    im = im.resize((1920, 1080), Image.LANCZOS, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
    im.save(DESTINO / f"{i + 1:04d}.png")
print(N, "fotogramas en", DESTINO)
