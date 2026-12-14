"""PNG con transparencia (assets/render/<nombre>/{l,p}) → WebP sobre el color de la sección.

  python scripts/frames.py airpods F6F5F2 [--q 72] [--qp 68] [--salida airpods]

Escribe public/seq/<salida>/{l,p}/0001.webp…, poster.webp, poster-p.webp, final.webp,
final-p.webp y manifest.json. Avisa si una variante pasa del presupuesto (10 MB l / 5 MB p).
"""
import argparse
import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
PRESUPUESTO = {"l": 10 * 1024 * 1024, "p": 5 * 1024 * 1024}
MEDIDAS = {"l": (1600, 900), "p": (720, 1080)}


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def convertir(png, destino, fondo, calidad, medidas):
    im = Image.open(png).convert("RGBA")
    if im.size != medidas:
        im = im.resize(medidas, Image.LANCZOS)
    base = Image.new("RGBA", im.size, fondo + (255,))
    base.alpha_composite(im)
    base.convert("RGB").save(destino, "WEBP", quality=calidad, method=6)
    return destino.stat().st_size


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("nombre")
    ap.add_argument("fondo")
    ap.add_argument("--q", type=int, default=72)
    ap.add_argument("--qp", type=int, default=68)
    ap.add_argument("--salida")
    a = ap.parse_args()
    fondo = hex_rgb(a.fondo)
    salida = RAIZ / "public" / "seq" / (a.salida or a.nombre)
    manifest = {"pattern": "{dir}/%04d.webp", "start": 1, "fondo": f"#{a.fondo.lstrip('#').upper()}"}
    for v, q in (("l", a.q), ("p", a.qp)):
        origen = RAIZ / "assets" / "render" / a.nombre / v
        pngs = sorted(origen.glob("*.png"))
        if not pngs:
            print(f"[{v}] sin fotogramas en {origen}")
            continue
        (salida / v).mkdir(parents=True, exist_ok=True)
        with ThreadPoolExecutor(8) as ex:
            tam = list(ex.map(lambda t: convertir(t[1], salida / v / f"{t[0] + 1:04d}.webp", fondo, q, MEDIDAS[v]), enumerate(pngs)))
        total = sum(tam)
        w, h = MEDIDAS[v]
        manifest[v] = {"dir": v, "total": len(pngs), "ancho": w, "alto": h}
        sufijo = "" if v == "l" else "-p"
        convertir(pngs[0], salida / f"poster{sufijo}.webp", fondo, 80, MEDIDAS[v])
        convertir(pngs[-1], salida / f"final{sufijo}.webp", fondo, 80, MEDIDAS[v])
        aviso = "  ⚠ SOBRE PRESUPUESTO" if total > PRESUPUESTO[v] else ""
        print(f"[{v}] {len(pngs)} fotogramas · {total / 1048576:.2f} MB · q{q}{aviso}")
    manifest["total"] = manifest.get("l", manifest.get("p", {})).get("total", 0)
    (salida / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
