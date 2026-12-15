# Plan v2 — realismo de producto y hero en movimiento (Cénit)

Aprobado por el orquestador el 2026-12-14 (Steven delegó la aprobación: es web de portafolio).
Empieza **solo después de cerrar la fase 7** del plan original.

## Problema (feedback de Steven)
- Los modelos procedurales parecen copias baratas: el iPhone no tiene logo, la isla de cámaras,
  los bordes, botones ni proporciones reales. Igual con AirPods y Watch.
- El hero es una imagen estática: "se ve feo". Lo quiere en movimiento, como los videos de apple.com.

## Objetivo
Productos que se lean como los reales (revendedor de productos originales: el producto se muestra tal
como es, logo incluido) y una portada que se mueva sola desde el primer segundo. La marca de la tienda
sigue siendo Cénit; no se copian fotos, videos, textos ni código de apple.com.

## Fases v2 (cada una: build verde, revisión visual 390/768/1440, commit en español sin atribución, push)

### V2.1 Modelos fieles
- Buscar con `blender-mcp` (`search_assets` en Sketchfab/Poly Haven) modelos detallados de
  iPhone 17 Pro (o 16 Pro si no hay), AirPods Pro con estuche (tapa separable) y Apple Watch.
  Licencia CC0/CC-BY o descarga gratuita que permita uso comercial; anotar en `CREDITOS.md`.
- Si un producto no tiene modelo usable: `generate_3d` de Higgsfield desde una imagen de referencia
  propia (GPT/Nano Banana). **Tope total de Higgsfield para toda la v2: 30 créditos** (saldo actual
  247,5; Steven los necesita para otras webs). Estimar costo antes de cada llamada y anotarlo.
- Revisar contra fotos reales: logo trasero, módulo triple de cámara + flash + LiDAR, Camera Control,
  marco con radios correctos, pantalla con Dynamic Island. Materiales: titanio/aluminio anodizado con
  micro-rugosidad, vidrio esmerilado trasero, lentes con zafiro y anillos.

### V2.2 Iluminación y re-render de secuencias
- Estudio con HDRI suave + softboxes de área + rim light; profundidad de campo leve; fondo del color de
  la sección. Cycles en la RTX 4070 con denoiser.
- Re-renderizar: giro del iPhone (naranja, azul, plata), apertura de AirPods, cambio de correa del Watch.
  Mismo número de fotogramas y presupuesto (≤10 MB escritorio, ≤5 MB móvil por secuencia).
- Retoque con IA solo en imágenes fijas (pósters, catálogo, OG) con Nano Banana / ChatGPT en Chrome
  (Steven ya tiene sesión iniciada). No pasar las secuencias por IA fotograma a fotograma (parpadea).

### V2.3 Hero en movimiento
- Reemplazar la imagen del hero por un clip en bucle renderizado en Blender (6–8 s): el iPhone entra,
  gira mostrando cámaras y pantalla y cambia de color naranja → azul → plata.
- Entregar MP4 H.264 + WebM (AV1/VP9), versión vertical para móvil, `autoplay muted loop playsinline`,
  póster WebP como LCP, carga diferida del video; con reduced-motion se queda el póster.
- Texto del hero entra por líneas sobre el clip; contraste AA.
- Alternativa solo si el clip no convence: modelo GLB (Draco, ≤3 MB) con three.js que gira solo y
  sigue el puntero. Elegir por calidad visual y rendimiento móvil.

### V2.4 Quitar los vacíos
- Eliminar la pantalla negra entre el hero y la sección del iPhone; transiciones encadenadas.

### V2.5 Calidad y publicación
- Playwright de nuevo (escritorio, tablet, móvil, reduced-motion).
- Lighthouse móvil ≥ 80 rendimiento, ≥ 90 el resto.
- Actualizar README del proyecto y `CREDITOS.md`; push y verificar en vivo.
- Al terminar: crear el archivo `V2-LISTO.txt` en la raíz del proyecto (sin commitearlo; añadirlo a
  `.gitignore`) con un resumen de 5–10 líneas: URL, commits, créditos de Higgsfield gastados, pendientes.
