"""Foto real -> ficha de tienda: recorta el producto con rembg (sin retocarlo), lo centra en un lienzo
4:5 con el fondo de la tienda y una sombra de contacto suave, y lo guarda en WebP.

Uso: python scripts/foto_producto.py <original> <salida.webp> [--recorte x0,y0,x1,y1] [--alto 0.78]
     [--modelo isnet-general-use] [--sin-base] [--gira 0]
- --recorte: zona del original (fracciones 0-1) antes de recortar el fondo.
- --sin-base: borra lo que sobresale por debajo del producto (soportes de tienda).
"""
import argparse, io
from PIL import ImageOps
import numpy as np
from PIL import Image, ImageFilter
from rembg import remove, new_session

FONDO = (236, 235, 231)  # --color-niebla
W, H = 1000, 1250

ap = argparse.ArgumentParser()
ap.add_argument("orig"); ap.add_argument("salida")
ap.add_argument("--recorte", default="0,0,1,1")
ap.add_argument("--alto", type=float, default=0.74)
ap.add_argument("--ancho", type=float, default=0.80)
ap.add_argument("--modelo", default="isnet-general-use")
ap.add_argument("--corte-abajo", type=float, default=None, help="fracción del alto del producto a partir de la cual se borra (soporte)")
ap.add_argument("--gira", type=float, default=0)
ap.add_argument("--borrar", action="append", default=[], help="x0,y0,x1,y1 en fracciones de la caja del producto: zona sin producto (cables, soportes) que se vacía")
ap.add_argument("--quita-soporte", action="store_true")
ap.add_argument("--piezas", type=float, default=0.08, help="conserva piezas con al menos esta fracción del tamaño de la mayor")
ap.add_argument("--sangrado", type=float, default=None, help="corta el producto a esta fracción de su alto y lo apoya en el borde inferior (oculta soportes de tienda)")
ap.add_argument("--completar", type=float, default=None, help="alto/ancho real del producto: rehace la parte que tapa el soporte (teléfonos de exhibición)")
ap.add_argument("--completar-desde", type=float, default=0.9, help="fracción del alto visible donde empieza lo que tapa el soporte")
ap.add_argument("--mascara", default=None, help="guarda la máscara para revisarla")
ap.add_argument("--telefono", action="store_true", help="teléfono de frente sobre un soporte más ancho que él: el contorno sale del propio teléfono (lados de la parte sin soporte, borde de abajo medido en la foto, esquinas de abajo en espejo de las de arriba); el contenido es la foto tal cual")
ap.add_argument("--fondo-propio", action="store_true", help="imagen de estudio sobre fondo liso (generada): no se recorta; se iguala su fondo al de la tienda y se conserva su sombra")
a = ap.parse_args()

if a.fondo_propio:
    src = np.asarray(Image.open(a.orig).convert("RGB")).astype(np.float32)
    h0, w0, _ = src.shape
    esquinas = np.concatenate([src[:40, :40], src[:40, -40:], src[-40:, :40], src[-40:, -40:]]).reshape(-1, 3)
    src = (src + (np.array(FONDO) - esquinas.mean(axis=0))).clip(0, 255)
    dif = np.abs(src - np.array(FONDO)).max(axis=2) > 10
    from scipy import ndimage as _nd
    dif = _nd.binary_opening(dif, iterations=2)
    ys, xs = np.where(dif)
    top, bot, izq, der = ys.min(), ys.max(), xs.min(), xs.max()
    k = min(W * a.ancho / (der - izq + 1), H * a.alto / (bot - top + 1))
    img = Image.fromarray(src.astype(np.uint8)).resize((round(w0 * k), round(h0 * k)), Image.LANCZOS)
    pw, ph = (der - izq + 1) * k, (bot - top + 1) * k
    px, py = (W - pw) / 2 - izq * k, (H - ph) * 0.5 - top * k
    lienzo = Image.new("RGB", (W, H), FONDO)
    lienzo.paste(img, (round(px), round(py)))
    lienzo.save(a.salida, "WEBP", quality=86, method=6)
    print(a.salida, (round(pw), round(ph)), f"x{k:.2f}")
    raise SystemExit

im = Image.open(a.orig)
im = ImageOps.exif_transpose(im).convert("RGB")
if a.gira: im = im.rotate(a.gira, expand=True, resample=Image.BICUBIC)
x0, y0, x1, y1 = map(float, a.recorte.split(","))
im = im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height)))
if max(im.size) > 2400: im.thumbnail((2400, 2400), Image.LANCZOS)
rgba = remove(im, session=new_session(a.modelo), post_process_mask=True)
al = np.asarray(rgba.getchannel("A")).astype(np.float32)
# Solo las piezas grandes: fuera motas sueltas y restos del fondo.
from scipy import ndimage
lab, n = ndimage.label(al > 40)
if n > 1:
    tam = ndimage.sum(np.ones_like(al), lab, range(1, n + 1))
    keep = [i + 1 for i, t in enumerate(tam) if t >= tam.max() * a.piezas]
    al = al * np.isin(lab, keep)
ys, xs = np.where(al > 40)
top, bot, izq, der = ys.min(), ys.max(), xs.min(), xs.max()
if a.corte_abajo is not None:
    c = int(top + (bot - top) * a.corte_abajo)
    al[c:, :] = 0
    ys, xs = np.where(al > 40); top, bot, izq, der = ys.min(), ys.max(), xs.min(), xs.max()
rgba.putalpha(Image.fromarray(al.clip(0, 255).astype(np.uint8)))
if a.telefono:
    # Lados: rectas ajustadas al borde del teléfono en el tramo 15-45 % del alto, donde solo hay teléfono.
    alto_v = bot - top
    filas = np.arange(int(top + alto_v * 0.15), int(top + alto_v * 0.45))
    li = np.array([np.argmax(al[y] > 128) for y in filas])
    ld = np.array([al.shape[1] - 1 - np.argmax(al[y, ::-1] > 128) for y in filas])
    pi, pd = np.polyfit(filas, li, 1), np.polyfit(filas, ld, 1)
    ancho_t = float(np.median(ld - li))
    # Borde de abajo: el salto de oscuro (marco) a claro (soporte) más fuerte en la franja central.
    gris = np.asarray(im.convert("L")).astype(np.float32)
    cx = int((np.polyval(pi, top + alto_v * 0.5) + np.polyval(pd, top + alto_v * 0.5)) / 2)
    franja = gris[:, cx - int(ancho_t * 0.3):cx + int(ancho_t * 0.3)].mean(axis=1)
    desde = int(top + ancho_t * 1.6)                     # un teléfono mide más de 1,6 veces su ancho
    salto = franja[desde + 3:] - franja[desde:-3]
    fondo_y = desde + int(np.argmax(salto)) + 1
    # Esquinas de abajo: perfil de las de arriba, en espejo.
    tapa = int(ancho_t * 0.2)
    nuevo = np.zeros_like(al)
    nuevo[top:fondo_y + 1] = 0
    xs_ = np.arange(al.shape[1])[None, :]
    for y in range(top, fondo_y + 1):
        xi, xd = np.polyval(pi, y), np.polyval(pd, y)
        fila = np.clip(np.minimum(xs_[0] - xi + 1, xd - xs_[0] + 1), 0, 1) * 255
        d = fondo_y - y
        if d < tapa:                                     # esquina: mismo hueco lateral que arriba
            arriba = al[top + d]
            hi = np.argmax(arriba > 128) - np.polyval(pi, top + d)
            hd = np.polyval(pd, top + d) - (al.shape[1] - 1 - np.argmax(arriba[::-1] > 128))
            fila = np.clip(np.minimum(xs_[0] - (xi + hi) + 1, (xd - hd) - xs_[0] + 1), 0, 1) * 255
            if arriba.max() <= 128: fila[:] = 0
        nuevo[y] = fila
    # Esquinas de arriba: el recorte de rembg (forma real). Del resto manda el contorno, que deja
    # fuera cualquier resto del soporte que asome por los lados.
    nuevo[top:top + tapa] = np.minimum(al[top:top + tapa], nuevo[top:top + tapa])
    al = nuevo
    ys, xs = np.where(al > 40); top, bot, izq, der = ys.min(), ys.max(), xs.min(), xs.max()
    print("telefono: ancho", round(ancho_t), "alto", fondo_y - top, "proporcion", round((fondo_y - top) / ancho_t, 3))
    rgba.putalpha(Image.fromarray(al.clip(0, 255).astype(np.uint8)))
if a.mascara: rgba.getchannel("A").save(a.mascara)
if a.borrar:
    for z in a.borrar:
        bx0, by0, bx1, by1 = map(float, z.split(","))
        bw, bh = der - izq, bot - top
        al[int(top + by0 * bh):int(top + by1 * bh) + 1, int(izq + bx0 * bw):int(izq + bx1 * bw) + 1] = 0
    ys, xs = np.where(al > 40); top, bot, izq, der = ys.min(), ys.max(), xs.min(), xs.max()
    rgba.putalpha(Image.fromarray(al.clip(0, 255).astype(np.uint8)))
if a.quita_soporte:
    # El soporte de exhibición es más estrecho que el producto: el producto acaba en la última fila
    # que aún tiene al menos el 60 % del ancho máximo.
    anchos = (al > 40).sum(axis=1)
    filas = np.where(anchos >= anchos.max() * 0.6)[0]
    bot = int(filas.max())
    al[bot + 1:, :] = 0
    rgba.putalpha(Image.fromarray(al.clip(0, 255).astype(np.uint8)))
if a.sangrado is not None:
    bot = int(top + (bot - top) * a.sangrado)
if a.completar is not None:
    # El soporte tapa la parte baja del teléfono. Se corta por encima de él y se rehace el tramo que
    # falta con el propio teléfono: el cuerpo estira el tramo liso de la espalda que queda justo
    # encima, y las esquinas de abajo copian (en espejo) la forma de las de arriba. El alto sale de
    # las proporciones reales (alto/ancho).
    arr = np.asarray(rgba).astype(np.float32)
    corte = int(top + (bot - top) * a.completar_desde)
    mitad = (al[top + (corte - top) // 2] > 40)
    ancho = int(mitad.sum())
    alto = int(round(ancho * a.completar))
    falta = top + alto - corte
    if falta > 0:
        tapa = int(round(ancho * 0.16))           # alto de la esquina redondeada
        banda = arr[corte - int(alto * 0.08):corte]
        cuerpo = np.asarray(Image.fromarray(banda.clip(0, 255).astype(np.uint8)).resize((arr.shape[1], falta), Image.BICUBIC)).astype(np.float32)
        alfa = np.repeat(arr[corte - 1:corte, :, 3], falta, axis=0)
        espejo = arr[top:top + tapa, :, 3][::-1]
        n = min(tapa, falta)
        alfa[-n:] = np.minimum(alfa[-n:], espejo[-n:])
        cuerpo[:, :, 3] = alfa
        # Canto metálico en las esquinas de abajo: el color del marco lateral, en un aro de 3 px.
        opaca = arr[corte - 1, :, 3] > 128
        xs_ = np.where(opaca)[0]
        marco = np.concatenate([arr[corte - 1, xs_[:3], :3], arr[corte - 1, xs_[-3:], :3]]).mean(axis=0)
        m = cuerpo[:, :, 3] > 128
        dentro = ndimage.binary_erosion(m, iterations=3)
        aro = m & ~dentro
        aro[: max(0, falta - tapa)] = False
        cuerpo[aro, :3] = 0.35 * cuerpo[aro, :3] + 0.65 * marco
        nuevo = np.zeros((max(arr.shape[0], top + alto + 2), arr.shape[1], 4), np.float32)
        nuevo[:corte] = arr[:corte]
        nuevo[corte:corte + falta] = cuerpo
        rgba = Image.fromarray(nuevo.clip(0, 255).astype(np.uint8), "RGBA")
        bot = corte + falta - 1
prod = rgba.crop((izq, top, der + 1, bot + 1))
k = min(W * a.ancho / prod.width, H * a.alto / prod.height)
prod = prod.resize((max(1, round(prod.width * k)), max(1, round(prod.height * k))), Image.LANCZOS)
if k > 1:  # ampliada: un enfoque leve devuelve el detalle que pierde el reescalado
    rgb = prod.convert("RGB").filter(ImageFilter.UnsharpMask(radius=1.6, percent=60, threshold=2)); rgb.putalpha(prod.getchannel("A")); prod = rgb
lienzo = Image.new("RGB", (W, H), FONDO)
px, py = (W - prod.width) // 2, int((H - prod.height) * 0.48)
if a.sangrado is not None:
    py = H - prod.height
# sombra de contacto: elipse difusa bajo la base
sombra = Image.new("L", (W, H), 0)
from PIL import ImageDraw
d = ImageDraw.Draw(sombra)
d.ellipse((px + prod.width * 0.12, py + prod.height - 14, px + prod.width * 0.88, py + prod.height + 18), fill=120)
sombra = sombra.filter(ImageFilter.GaussianBlur(18))
if a.sangrado is None:
    lienzo.paste(Image.new("RGB", (W, H), (160, 158, 152)), (0, 0), sombra)
lienzo.paste(prod, (px, py), prod)
lienzo.save(a.salida, "WEBP", quality=86, method=6)
print(a.salida, prod.size, f"x{k:.2f}")
