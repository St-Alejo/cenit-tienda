"""Quita la pieza ovalada que la IA dibujó en el canto izquierdo del iPhone 17 Pro (visto de
espaldas, a la derecha). El 17 Pro real no lleva nada ahí: en ese lado solo van el botón de
acción y el volumen; el Control de Cámara está en el otro lado.

Busca la pieza en cada fotograma con una plantilla a varias escalas y, si aparece, rellena su caja
(algo ampliada) interpolando cada columna en vertical entre el canto de arriba y el de abajo: el
canto es una franja metálica vertical, así sus brillos siguen intactos.

  quitar(fotogramas) -> (fotogramas, índices tocados)
"""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
# Fotograma de referencia y caja de la pieza (recorte de la secuencia azul original).
REFERENCIA = ("scripts/ovalo-referencia.png", (0, 0, 28, 84))


def _gris(a):
    return cv2.cvtColor(a, cv2.COLOR_RGB2GRAY).astype(np.float32)


def plantilla():
    ruta, (x, y, w, h) = REFERENCIA
    return _gris(np.asarray(Image.open(RAIZ / ruta).convert("RGB")))[y:y + h, x:x + w]


def buscar(a, tpl, escalas=np.arange(0.6, 1.9, 0.05)):
    g = _gris(a); mejor = (-1.0, 0, 0, 0, 0)
    for s in escalas:
        t = cv2.resize(tpl, (max(6, int(tpl.shape[1] * s)), max(6, int(tpl.shape[0] * s))))
        if t.shape[0] >= g.shape[0] or t.shape[1] >= g.shape[1]:
            continue
        r = cv2.matchTemplate(g, t, cv2.TM_CCOEFF_NORMED)
        _, mv, _, ml = cv2.minMaxLoc(r)
        if mv > mejor[0]:
            mejor = (mv, ml[0], ml[1], t.shape[1], t.shape[0])
    return mejor


def rellenar(a, caja):
    x, y, w, h = caja
    a = a.astype(np.float32)
    y0 = max(1, int(y - 0.3 * h)); y1 = min(a.shape[0] - 2, int(y + 1.3 * h))
    x0 = max(0, x - 5); x1 = min(a.shape[1], x + w + 5)
    arriba, abajo = a[y0 - 1, x0:x1].copy(), a[y1 + 1, x0:x1].copy()
    n = y1 - y0 + 1
    for k in range(n):
        f = (k + 1) / (n + 1)
        a[y0 + k, x0:x1] = (1 - f) * arriba + f * abajo
    return a.clip(0, 255).astype(np.uint8)


def quitar(fotogramas, umbral=0.8):
    tpl = plantilla(); out, tocados = [], []
    for i, im in enumerate(fotogramas):
        a = np.asarray(im.convert("RGB"))
        mv, x, y, w, h = buscar(a, tpl)
        if mv >= umbral:
            a = rellenar(a, (x, y, w, h)); tocados.append((i, round(mv, 3)))
        out.append(Image.fromarray(a))
    return out, tocados


def _seguir(g, tpl, caja, radio=40):
    x, y, w, h = caja; mejor = (-1.0,)
    for sw in (0.94, 0.97, 1.0, 1.03, 1.06):
        for sh in (0.94, 0.97, 1.0, 1.03, 1.06):
            W, H = max(6, round(w * sw)), max(6, round(h * sh))
            t = cv2.resize(tpl, (W, H))
            X0, Y0 = max(0, x - radio), max(0, y - radio)
            z = g[Y0:min(g.shape[0], y + h + radio), X0:min(g.shape[1], x + w + radio)]
            if z.shape[0] < H or z.shape[1] < W:
                continue
            r = cv2.matchTemplate(z, t, cv2.TM_CCOEFF_NORMED)
            _, mv, _, ml = cv2.minMaxLoc(r)
            if mv > mejor[0]:
                mejor = (mv, X0 + ml[0], Y0 + ml[1], W, H)
    return mejor


def quitar_seguido(fotogramas, ancla=0.85, minimo=0.6, reconoce=0.0):
    """Para clips con giro: ancla en el fotograma donde la pieza se ve mejor y la sigue hacia
    delante y hacia atrás (plantilla que se actualiza) hasta que deja de verse."""
    arr = [np.asarray(im.convert("RGB")) for im in fotogramas]
    tpl0 = plantilla()
    puntos = [(buscar(a, tpl0), i) for i, a in enumerate(arr)]
    (mv, x, y, w, h), i0 = max(puntos, key=lambda p: p[0][0])
    if mv < ancla:
        return list(fotogramas), [], {}
    cajas = {i0: (x, y, w, h, mv)}
    for paso in (1, -1):
        c = (x, y, w, h); g = _gris(arr[i0]); tpl = g[y:y + h, x:x + w]; i = i0 + paso
        while 0 <= i < len(arr):
            g = _gris(arr[i]); m = _seguir(g, tpl, c)
            if m[0] < minimo:
                break
            c = m[1:]; cajas[i] = (*c, m[0])
            tpl = g[c[1]:c[1] + c[3], c[0]:c[0] + c[2]]; i += paso
    # Puntuación de la plantilla original en cada caja seguida (informativa). Con reconoce=0 se
    # rellena todo lo seguido: sobre el canto liso la interpolación vertical deja el canto igual.
    for i in list(cajas):
        x, y, w, h = cajas[i][:4]; g = _gris(arr[i])
        t = cv2.resize(tpl0, (w, h)); z = g[max(0, y - 6):y + h + 6, max(0, x - 6):x + w + 6]
        cajas[i] = (x, y, w, h, float(cv2.matchTemplate(z, t, cv2.TM_CCOEFF_NORMED).max())
                    if z.shape[0] >= h and z.shape[1] >= w else 0.0)
    tocar = {i: c for i, c in cajas.items() if c[4] >= reconoce}
    out = [Image.fromarray(rellenar(a, tocar[i][:4])) if i in tocar else fotogramas[i] for i, a in enumerate(arr)]
    return out, sorted((i, round(c[4], 3)) for i, c in tocar.items()), cajas
