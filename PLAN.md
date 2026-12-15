# Cénit — tienda de productos Apple en Colombia (proyecto 27)

Negocio ficticio para el portafolio. Revendedor autorizado ficticio de iPhone, AirPods, Apple
Watch, iPad y Mac, con tiendas en Bogotá y Medellín y entrega en todo el país.

## Marca

- **Nombre:** **Cénit**: el punto más alto del cielo, justo encima de ti.
  - Es corto, en español, y la tilde le da acento local.
  - No se parece a Apple ni usa una manzana.
- **Logotipo:** la palabra «cénit» en minúsculas, en Geist Semibold con tracking −0,04 em, y un
  punto naranja suspendido sobre la «i» (el cénit). Isotipo: ese punto dentro de un arco fino.
- **Lema:** «Lo que quieres, en su punto más alto.» / EN: «What you want, at its highest point.»
- **Tono:** directo, cálido, colombiano sin folclor.
  - Frases cortas, cifras concretas, tuteo.
  - Nada de «¡increíble!». Habla de entrega, garantía y cuotas como un buen asesor de tienda.
- **Paleta** (contraste AA verificado):

| Token | Hex | Uso | Contraste |
|---|---|---|---|
| `tinta` | `#0A0A0B` | texto principal, fondos oscuros | 19,6:1 sobre `hueso` |
| `hueso` | `#F6F5F2` | fondo claro principal | — |
| `niebla` | `#ECEBE7` | fondos alternos y tarjetas | — |
| `grafito` | `#6B6A66` | texto secundario sobre claro | 5,2:1 sobre `hueso` |
| `ceniza` | `#A1A09B` | texto secundario sobre oscuro | 7,6:1 sobre `tinta` |
| `cenit` | `#FF5A1F` | acento: punto del logo, CTA sobre oscuro, indicadores | 6,6:1 sobre `tinta` |
| `cenit-hondo` | `#B03A0A` | acento para texto/CTA sobre claro | 5,6:1 sobre `hueso`, 5,1:1 sobre `niebla` |
| `whatsapp` | `#0E7A40` | botón de pedido (texto blanco 5,4:1) | — |

- **Tipografía** (libre, autoalojada):
  - Geist Variable para títulos y cuerpo.
  - Geist Mono para cifras técnicas, precios y etiquetas.
  - Titulares con tracking −0,035 em e interlineado 0,95–1,05.
  - No se usa SF Pro.

## Storyboard de la landing (`/es`, `/en`)

Las alturas están en pantallas (vh) de recorrido. Cada secuencia de producto se pinta en un
canvas sticky, avanza con el scroll en ambos sentidos y tiene variante horizontal y vertical.

1. **Hero (100 vh, oscuro)**
   - El iPhone 17 Pro en naranja flota de perfil sobre negro con un halo cálido.
   - Titular por líneas: «Lo que quieres, / en su punto más alto.».
   - Debajo: «Originales, con garantía y entrega en 24 h en Bogotá y Medellín.».
   - Dos CTA: «Ver catálogo» y «Pedir por WhatsApp».
   - Al hacer scroll, el teléfono se escala hacia la cámara y da paso a la sección 2.
2. **iPhone: giro y cámaras (400 vh, pin, secuencia `iphone` de 180 fotogramas)**
   - 0–25 %: el teléfono gira de frente (pantalla encendida con fondo propio) a perfil.
     Rótulo «Titanio. Delgado donde importa.».
   - 25–55 %: sigue girando hasta la espalda y la cámara se acerca a los tres lentes.
     Rótulo «Tres cámaras de 48 MP.» con cifras en Mono.
   - 55–85 %: plano lateral y botones. «Control de cámara al alcance del pulgar».
   - 85–100 %: vuelve de frente y se encoge.
   - Selector de color (naranja, azul profundo, plata): cambia la secuencia cargada (secuencias
     paralelas en 3 colores; el cambio se hace con fundido cruzado entre lienzos).
3. **AirPods: apertura (300 vh, pin, secuencia `airpods` de 160 fotogramas, fondo claro)**
   - El estuche cerrado se ve de tres cuartos.
   - La tapa se abre y los dos auriculares suben del estuche, giran 180° y quedan flotando
     separados.
   - Texto que se enciende de gris a tinta: «Silencio, cuando lo pides.».
   - Tres datos entran escalonados: cancelación activa, 30 h de batería con estuche, USB-C.
4. **Apple Watch: cambio de correa (300 vh, pin, secuencia `watch` de 160 fotogramas)**
   - El reloj de frente.
   - La correa deportiva se desliza hacia afuera, entra la correa de tejido trenzado y luego
     la de eslabones metálicos.
   - Fichas de correa que avanzan al compás del scroll y se pueden pulsar para saltar a esa parte.
5. **iPad y Mac (200 vh)**
   - Dos imágenes grandes con parallax por capas: escritorio en un apartamento de Medellín con
     MacBook Air; iPad con lápiz en un café de Bogotá.
   - Escala con pin: la imagen pasa del 80 % al 100 % del ancho y el titular se queda.
6. **Por qué comprar aquí (100 vh)**
   - Cuatro tarjetas que entran escalonadas: garantía oficial de 1 año, hasta 24 cuotas sin
     interés con bancos aliados, recibimos tu equipo usado, entrega en 24 h.
7. **Catálogo destacado**
   - Carrusel horizontal de 6 productos con puntos de color, precio en COP y «Pedir».
8. **Cierre WhatsApp (oscuro)**
   - El punto naranja del logo crece hasta llenar el fondo.
   - «¿Dudas? Te asesoramos por WhatsApp en minutos.» y botón.
   - Horario y tiendas.

Páginas de tienda: `/catalogo` con filtros (categoría, precio, capacidad), `/producto/[slug]` con
galería, variantes (color, capacidad), precio en COP, cuotas y botón WhatsApp, y carrito local
(`/carrito`) que arma el mensaje de pedido.

## Técnica

- **Stack:** Next.js 16 (App Router) + TS + Tailwind 4 + GSAP/ScrollTrigger + Lenis. Rutas `/es` y
  `/en` con diccionarios propios (patrón de Páramo).
- **Secuencias:** motor `lib/secuencia.ts` de Páramo, con estas mejoras:
  - varias secuencias por página;
  - descarga cuando la sección está a 1,5 pantallas;
  - póster de inicio y de fin;
  - cambio de color.
  - Formato WebP:
    - 1600×900 (l) a calidad 72 y 720×1080 (p) a calidad 70;
    - presupuesto ≤ 10 MB l / ≤ 5 MB p por secuencia.
- **Renders:** Blender 5.2 + Cycles en la RTX 4070 (OptiX, 96–128 muestras + denoiser).
  Productos modelados por código (`scripts/blender/*.py`, reproducibles) con biselados reales,
  materiales PBR (aluminio/titanio anodizado, vidrio, plástico brillante blanco, silicona) y luz
  de estudio de tres puntos + HDRI CC0 de Poly Haven. Fondo del color exacto de la sección para
  que el canvas se funda con la página.
- **Reduced-motion / sin JS:** póster final + textos en flujo normal; sin pins.
- **Accesibilidad:** contraste AA; foco visible; el texto sobre las secuencias siempre va en el DOM.

## Estado

- [x] Fase 0: investigación, marca, storyboard
- [x] Fase 1: proyecto base + repo + Vercel + ScrollSequence
- [x] Fase 2: renders 3D (iPhone naranja, azul y plata, AirPods, Watch)
- [x] Fase 3: imágenes IA (ChatGPT, Gemini): hero, escenas iPad/Mac, og y 18 fotos de catálogo
- [x] Fase 4: landing completa (selector de color con 3 secuencias, cierre con la marca, titulares con máscara)
- [x] Fase 5: tienda (catálogo con filtros, ficha, carrito y pedido por WhatsApp; relacionados en carrusel en móvil)
- [x] Fase 6: calidad (65 E2E en Chromium y WebKit, axe sin fallos graves, Lighthouse móvil 93/100/100/100 en inicio, GIF y comparación con apple.com)
- [x] Fase 7: publicación (README con capturas y GIF, sitio en vivo verificado en ES y EN)
