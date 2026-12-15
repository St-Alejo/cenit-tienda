# Investigación — lenguaje de movimiento de apple.com (dic. 2026)

Recorrido con Playwright + Chrome local a 1440×900, rueda de 450 px cada 350 ms. Capturas y
`datos.json` en `research/capturas/` (fuera del repo). Claude in Chrome se congeló en apple.com
(el renderer no respondía a CDP), así que se usó Playwright.

## AirPods Pro 3 (/airpods-pro) — la referencia más rica

- Página de **32 pantallas**. Secciones (inicio · alto, en pantallas):
  bienvenida 0,1 · 1 → highlights 1,1 · 1,4 → visor de producto 2,4 · 1,2 →
  historias de producto 3,6 · **19,8** (con subsecciones de 3 pantallas cada una: ruido, audio,
  personalización, fitness, salud auditiva) → batería 20,9 · 2,5 → comparación 24,4 · 2,9.
- **Medio**: no usan secuencias de imágenes. Usan `<video>` MP4 por escena (`anim/hero`,
  `anim/initial`, `fit-feel`, `heart-rate`, `touch-controls`, `case`), cada uno con
  `*_startframe.jpg` y `*_endframe.jpg` como póster de entrada y de salida.
  El video se reproduce al entrar (no scrub) en el visor de producto. En historias, el medio es
  `position: sticky` (`positioned-media-element pin-offset`) y el texto sube encima.
- **Coreografías observadas**:
  1. *Titular que se enciende*: titular grande centrado («The sound of science.») que entra en
     gris claro (#86868b) y pasa a negro al llegar al centro. El párrafo sale debajo con retraso.
  2. *Pin de 2,5 pantallas* (`sticky-element`, top 7,6): el producto queda fijo mientras cambian
     3–4 bloques de texto laterales.
  3. *Fondo que invierte*: de gris claro #f5f5f7 a negro en la sección de audio, con un arco de
     luz iridiscente que crece con el scroll (escala 0,6 → 1,2).
  4. *Galería horizontal* con paginador de puntos y botón de reproducir/pausar (`aap-media-card-gallery`).
  5. *Contadores* «2x / 4x more» que entran con fade y desplazamiento de 20–30 px.
  6. *Cifras de batería* con barra que crece.
- **Ritmo**: cada bloque de texto aparece con fade + `translateY(≈30 px)` en ~0,6–0,8 s,
  curva de salida tipo `cubic-bezier(.25,.1,.25,1)` / `ease-out`, escalonado ~0,1 s.
  Los pins duran entre 2,5 y 3,3 pantallas.
- **Composición**: mucho blanco (#fff y #f5f5f7), producto centrado y enorme, titulares de
  56–80 px con tracking negativo, eyebrow pequeño en gris encima del titular, navegación local
  pegajosa con CTA azul en píldora.

## iPhone (/iphone, la URL de 17 Pro redirige)

- Página índice de 18,5 pantallas: carrusel «Explore the lineup» con fichas por modelo
  (foto en pie, puntos de color, nombre, frase, «Learn more» + «Buy»), bloque «Why Apple is the
  best place to shop», «Essentials» y acordeón de ecosistema con imagen a la derecha.
- Patrón útil para nuestro **catálogo**: tarjetas con puntos de color que cambian la foto, y
  la franja «por qué comprar aquí» con tarjetas horizontales deslizables.

## Apple Watch (/apple-watch-series-11)

- En headless respondió con una página corta (8 pantallas) sin pins. No aporta coreografía;
  el cambio de correa lo diseñamos nosotros (ver PLAN.md).

## Qué mejoramos

| apple.com | Cénit |
|---|---|
| Video MP4 que se reproduce al entrar; no sigue al scroll | Secuencias que **siguen al scroll** en ambos sentidos (scrub), en canvas |
| Sin variante vertical dedicada en varias escenas | Variante vertical (p) y horizontal (l) por secuencia |
| Mucho texto legal y menús | Tienda directa: precio en COP, cuotas y pedido por WhatsApp en cada producto |
| Reduced-motion: videos pausados | Reduced-motion: póster final + texto en flujo, sin pins |

## Prompts de imagen (GPT Image y Nano Banana)

- **GPT Image** responde mejor a una descripción fotográfica completa:
  - sujeto, superficie, luz (clave/relleno/contra), lente y apertura, paleta y formato;
  - qué NO debe haber (texto, logos, marcas de agua).
  - Pedir «sin texto ni logotipos» es esencial: tiende a inventar logos de manzana.
- **Nano Banana (Gemini 2.5/3 Flash Image)**:
  - Rinde con instrucciones narrativas («Una fotografía de…») más que con listas de etiquetas.
  - Respeta bien la relación de aspecto si se pide al inicio.
  - Para variaciones coherentes se pide «misma escena, cambia solo X».
  - Es mejor para escenas de estilo de vida y luz natural latinoamericana.
  - GPT Image es mejor para fondos de estudio limpios y degradados.
- Para la tienda **no se generan productos Apple con IA** (deformaría la forma y los logos).
  Los productos salen de Blender. La IA hace fondos, texturas, escenas de estilo de vida (manos,
  escritorios, calles de Bogotá/Medellín) y capas de atmósfera.

## Comparación con el resultado (fase 6)

Hoja local `research/capturas/comparacion.jpg` (no se publica): apple.com a la izquierda, Cénit a la derecha.

- **Ritmo de scroll:** igual en lo esencial. Las tres secuencias se fijan y avanzan en ambos sentidos. Los rótulos entran por tramos del recorrido. El titular de cada sección sube detrás de una máscara.
- **Lo que hacemos distinto:**
  - Selector de color que cambia la película completa del iPhone (naranja, azul y plata).
  - Fichas del Watch que saltan a cada correa.
  - Cierre de marca: el punto de «cénit» llena la pantalla.
- **Donde Apple sigue por delante:**
  - Microdetalle de los modelos: la rejilla y los orificios de los AirPods, la textura de las correas.
  - Vídeo intercalado entre las secuencias.
  - Los renders de Cénit son modelos procedurales en Cycles, limpios pero con menos detalle fino.
- **Peso:** las secuencias de Cénit pesan de 0,8 a 3,4 MB en escritorio y de 0,5 a 1,7 MB en móvil. Cada una empieza a descargarse cuando está a 1,5 pantallas.