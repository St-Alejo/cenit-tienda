# Créditos

## Iluminación (HDRI)

| Recurso | Autor | Licencia | Origen |
|---|---|---|---|
| Studio Small 09 | Poly Haven | CC0 | https://polyhaven.com/a/studio_small_09 |
| Studio Small 03 | Poly Haven | CC0 | https://polyhaven.com/a/studio_small_03 |

Se descargan en 2k a `assets/hdri/` (no se versionan):

```powershell
curl.exe -L -o assets/hdri/studio_small_09.hdr https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/studio_small_09_2k.hdr
```

## Modelos 3D

Los modelos del iPhone, los AirPods y el Apple Watch se construyen por código en
`scripts/blender/*.py` (geometría procedural, sin mallas de terceros) y se renderizan en
Cycles. La v2 los ajusta a las proporciones reales de cada producto (meseta de cámaras del
iPhone 17 Pro, ventana de vidrio trasera, logo, tallo corto de los AirPods Pro; caja de aluminio,
corona estriada, bisel negro y conectores de correa del Watch) para mostrarlos
tal como se venden; no usan archivos, imágenes ni texturas de Apple.

El clip del hero (`public/video/hero*`, `public/img/hero*.webp`) sale de `scripts/blender/hero.py`:
un render propio en bucle, codificado con `scripts/video_hero.py`.

## Fotografía generada con IA

Imágenes creadas para este proyecto, sin fotos ni material de Apple:

| Uso | Archivos | Herramienta |
|---|---|---|
| Escenas de iPad y Mac, imagen social | `public/img/escena-*.webp`, `public/og.jpg` | Gemini (Nano Banana) |
| Fotos de catálogo (serie de estudio sobre #ECEBE7) | `public/img/productos/*.webp` | ChatGPT (GPT Image) |

Los originales se recortan y comprimen a WebP con `scripts/fichas_fondo.py` (catálogo, 4:5)
y `scripts/escena.py` (escenas: versión 16:9 y recorte vertical `-p`).

## Tipografía

Geist y Geist Mono (Vercel), licencia SIL Open Font License 1.1, servidas con `next/font`.

## Aviso

Cénit es un negocio ficticio creado para un portafolio. No está afiliado a Apple Inc.
iPhone, AirPods, Apple Watch, iPad y Mac son marcas de Apple Inc., que se nombran solo
para describir los productos.
