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

## v3: fotos de partida y clips con IA

Los productos de la v3 salen de fotos fijas generadas con IA (Codex imagegen, GPT Image) y de
clips cortos de imagen a video con Kling 3.0 en Higgsfield (fotograma inicial y final). No se usan
fotos, videos ni texturas de Apple: las fotos reales de Wikimedia Commons que sirvieron para
comparar viven solo en `research/referencias/` (fuera de git) y no se publican.

Los clips se pasan a fotogramas WebP con `scripts/clip_frames.py`, que también lleva el fondo
al color exacto de cada sección.

### Registro de créditos de Higgsfield (tope v3: 80)

| # | Clip | Modelo | Créditos | Acumulado | Resultado |
|---|---|---|---|---|---|
| 1 | iPhone naranja, giro frente → espalda (5 s) | Kling 3.0 pro, sin audio | 8,75 | 8,75 | usado 0–3,75 s; desde ~4 s se lava la espalda |
| 2 | iPhone azul, giro frente → espalda (5 s) | Kling 3.0 pro, sin audio | 8,75 | 17,50 | usado 0–3,75 s; desde ~4 s se lava la espalda |
| 3 | iPhone plata, giro frente → espalda (5 s) | Kling 3.0 pro, sin audio | 8,75 | 26,25 | usado 0–3,75 s; desde ~4 s se lava la espalda |
| 4 | AirPods Pro, estuche se abre y salen los auriculares (5 s) | Kling 3.0 pro, sin audio | 8,75 | 35,00 | usado entero (5 s), sin deformaciones |

### Modelos 3D descargados (camino A)

Se encontraron modelos del iPhone 17 Pro en Sketchfab (naranja, azul y plata), pero la descarga
pide iniciar sesión y la extensión de Chrome no estaba conectada. No se descargó ninguno; la v3 usa
el camino B.

## Tipografía

Geist y Geist Mono (Vercel), licencia SIL Open Font License 1.1, servidas con `next/font`.

## Aviso

Cénit es un negocio ficticio creado para un portafolio. No está afiliado a Apple Inc.
iPhone, AirPods, Apple Watch, iPad y Mac son marcas de Apple Inc., que se nombran solo
para describir los productos.
