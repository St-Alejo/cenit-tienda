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
| Fotos de catálogo (hasta la v2; en la v3 se sustituyen por fotos reales, ver abajo) | `public/img/productos/*.webp` | ChatGPT (GPT Image) |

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

## Fotos de producto de la tienda (v3)

Fotos reales de Wikimedia Commons con licencia libre (uso comercial permitido). Proceso: recorte del
fondo con rembg (isnet / birefnet, en local), producto centrado en una ficha 4:5 con el fondo de la
tienda y una sombra de contacto. El producto no se retoca. En los teléfonos de exhibición el soporte
queda fuera del borde inferior de la ficha. Las adaptaciones de fotos CC BY-SA se publican con la
misma licencia. El crédito se muestra en cada ficha de producto (`lib/creditos.ts`).

| Ficha (`public/img/productos/`) | Foto original | Autor | Licencia | Notas |
|---|---|---|---|---|
| iphone-17-pro-naranja-v7.webp | [IPhone 17 Pro Max (Cosmic Orange) - Backside.jpg](https://commons.wikimedia.org/wiki/File:IPhone_17_Pro_Max_(Cosmic_Orange)_-_Backside.jpg) | AzureSaturn | CC0 | foto de un 17 Pro Max (mismo diseño que el 17 Pro) en la mano. **Retocada con IA:** se quitaron la mano, los dedos y la etiqueta de seguridad; color devuelto al de la foto |
| iphone-17-pro-azul-v7.webp | [IPhone 17 Pro.jpg](https://commons.wikimedia.org/wiki/File:IPhone_17_Pro.jpg) | 茅野ふたば | CC BY-SA 4.0 | foto completa sobre el soporte de tienda; el contorno de abajo se recorta siguiendo el propio teléfono. La ficha se publica con la misma licencia |
| iphone-17-pro-plata-v7.webp | [IPhone 17 Pro Max.jpg](https://commons.wikimedia.org/wiki/File:IPhone_17_Pro_Max.jpg) | 茅野ふたば | CC BY-SA 4.0 | ídem (17 Pro Max). Misma licencia |
| iphone-17-v7.webp | [IPhone 17 (Lavender) - Backside.jpg](https://commons.wikimedia.org/wiki/File:IPhone_17_(Lavender)_-_Backside.jpg) | AzureSaturn | CC0 | en la mano. **Retocada con IA:** mano, dedos y etiqueta de seguridad quitados; color devuelto al de la foto |
| iphone-air-v7.webp | [IPhone Air backside.jpg](https://commons.wikimedia.org/wiki/File:IPhone_Air_backside.jpg) | 茅野ふたば | CC BY-SA 4.0 | en la mano. **Retocada con IA:** mano y dedos quitados; color devuelto al de la foto. Misma licencia |
| airpods-pro-3.webp | [AirPods Pro 3 with case.jpg](https://commons.wikimedia.org/wiki/File:AirPods_Pro_3_with_case.jpg) | Auggie G | CC BY 3.0 | original pequeño (695 px): ampliado ×1,6 con un enfoque leve |
| airpods-4.webp | [AirPods 4 ANC and case.jpg](https://commons.wikimedia.org/wiki/File:AirPods_4_ANC_and_case.jpg) | SimplyPops | CC0 |  |
| watch-series-11.webp | [Apple Watch Series 10.png](https://commons.wikimedia.org/wiki/File:Apple_Watch_Series_10.png) | KK IN HK | Public domain | foto de un Series 10 (mismo diseño de caja que el Series 11); se usa el reloj de la derecha |
| watch-ultra-3-v8.webp | [Apple Watch Ultra Series 3 Natural Titanium Case.jpg](https://commons.wikimedia.org/wiki/File:Apple_Watch_Ultra_Series_3_Natural_Titanium_Case.jpg) | Genetichazzard | CC BY-SA 4.0 | **Imagen generada con IA** (Codex imagegen) a partir de esta foto como referencia del producto; pantalla con fondo abstracto propio, en la pose de los Series 11. Misma licencia |
| ipad-air-v8.webp | [IPad Air 11-inch (M3).jpg](https://commons.wikimedia.org/wiki/File:IPad_Air_11-inch_(M3).jpg) | 茅野ふたば | CC BY-SA 4.0 | **Imagen generada con IA** (Codex imagegen) a partir de esta foto como referencia del producto; pantalla con fondo abstracto propio; en azul (color del catálogo). Misma licencia |
| ipad-pro-v8.webp | [Apple iPad Pro 11-inch 2026-08-09 M5-powered 01.jpg](https://commons.wikimedia.org/wiki/File:Apple_iPad_Pro_11-inch_2026-08-09_M5-powered_01.jpg) | P1898 | CC BY 4.0 | **Imagen generada con IA** (Codex imagegen) a partir de esta foto como referencia del producto; pantalla con fondo abstracto propio |
| macbook-air-v8.webp | [MacBook Air (13-inch, M4, Silver).jpg](https://commons.wikimedia.org/wiki/File:MacBook_Air_(13-inch,_M4,_Silver).jpg) | AzureSaturn | CC0 | **Imagen generada con IA** (Codex imagegen) a partir de esta foto como referencia del producto; pantalla con fondo abstracto propio |
| macbook-pro-v8.webp | [MacBook Pro (14-inch, M5, Space Black).jpg](https://commons.wikimedia.org/wiki/File:MacBook_Pro_(14-inch,_M5,_Space_Black).jpg) | AzureSaturn | CC0 | **Imagen generada con IA** (Codex imagegen) a partir de esta foto como referencia del producto; pantalla con fondo abstracto propio |
| watch-tejida.webp | la misma de watch-series-11 | KK IN HK (foto) | Dominio público | correa cambiada con IA (Codex imagegen): solo se reemplazó la zona de la correa; caja, pantalla y corona idénticas píxel a píxel a la foto |
| watch-milanesa.webp | ídem | ídem | Dominio público | ídem, malla milanesa plateada |

Ronda 7: los teléfonos (17 Pro, 17, Air) se cambiaron por fotos donde el teléfono sale entero. Las
anteriores (Ahmad Ali Karim) tenían el tramo de abajo tapado por el soporte de exhibición; la ronda 6
lo rehizo estirando la espalda y se veía falso, así que se descartaron. El azul y el plata son fotos
completas sobre un soporte más ancho que el teléfono: el recorte sigue el contorno del propio
teléfono (`foto_producto.py --telefono`), sin añadir píxeles. El naranja, el 17 y el Air son fotos
del teléfono en la mano: Codex imagegen quitó la mano, los dedos y la etiqueta de seguridad, y
`scripts/mezcla_limpieza.py` devolvió el color al de la foto original (la IA lo saturaba).

Ronda 8: iPad Air, iPad Pro, MacBook Air 13, MacBook Pro 14 y Watch Ultra 3 dejan de ser recortes de
fotos de tienda (pantallas con menús y número de serie, wallpapers de macOS, ángulos y luces
distintos, bordes dentados). Son imágenes de producto de estudio generadas con Codex imagegen usando
la foto real de cada fila como referencia, con la misma luz, el mismo fondo y el mismo ángulo por
categoría (iPad de frente en horizontal; Mac abiertos en 3/4 frontal girados a la izquierda; Ultra en
la pose vertical de los Series 11) y la pantalla con un fondo abstracto propio en la paleta de Cénit.
Cada una se comparó con su foto: cámara frontal en el borde largo de los iPad, notch y puertos del
lado izquierdo en los Mac, corona con protector a la derecha y botón de Acción naranja en el Ultra.
La ficha dice «Imagen de producto generada con IA a partir de la foto de …». iPhone, AirPods y Series
11 siguen siendo las fotos reales recortadas: ya se veían de estudio.

No hay fotos libres del Series 10/11 con correa tejida ni con malla milanesa: esas dos variantes
son la foto real con la correa editada por IA, verificada contra la foto (diferencia 0 en la caja).

Descartadas: «2025-10-24 AirPods Pro 3 im Case.jpg» (lleva un correo grabado en el estuche) y las
renders generadas con IA de la v2 (espalda y perfil del 17 Pro, AirPods Pro abiertos), que tenían
detalles inventados (espalda sin logo, cámaras mal puestas).

## Aviso

Cénit es un negocio ficticio creado para un portafolio. No está afiliado a Apple Inc.
iPhone, AirPods, Apple Watch, iPad y Mac son marcas de Apple Inc., que se nombran solo
para describir los productos.
