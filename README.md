# Cénit — tienda de productos Apple

> Tienda colombiana de iPhone, AirPods, Apple Watch, iPad y Mac. Tiene una landing de scroll cinematográfico con renders 3D propios y el pedido se cierra por WhatsApp. Negocio ficticio creado para el portafolio.

**Demo:** https://cenit-tienda.vercel.app

![Captura](./docs/captura-desktop.png)

![Recorrido de la landing](./docs/recorrido.gif)

## Tipo y objetivo
- **Tipo:** e-commerce con landing experimental de scroll
- **Rubro:** revendedor de productos Apple en Bogotá y Medellín
- **Idioma:** ES-EN (`/es`, `/en`, con rutas traducidas: `/es/catalogo` ↔ `/en/catalog`)
- **Objetivo del sitio:** vender. El cliente elige el producto, la variante y la cantidad, y el pedido le llega al asesor por WhatsApp con el modelo, la capacidad, el color y el total en COP.

## Dirección de arte
- **Estilo:** vitrina de estudio, tomando el lenguaje de movimiento de las páginas de producto de apple.com sin copiar su código, sus imágenes, sus textos ni su fuente. El producto gira y se desarma mientras se hace scroll; los textos entran por líneas detrás de una máscara.
- **Marca propia:** «cénit», el punto más alto. El punto naranja del logo es el hilo de toda la página: al final crece hasta llenar la pantalla.
- **Paleta** (contrastes WCAG calculados en `PLAN.md`):

  | Color | Hex |
  |---|---|
  | tinta | `#0A0A0B` |
  | hueso | `#F6F5F2` |
  | niebla | `#ECEBE7` |
  | grafito | `#6B6A66` |
  | ceniza | `#A1A09B` |
  | cénit | `#FF5A1F` |
  | cénit hondo | `#B03A0A` |
  | WhatsApp | `#0E7A40` |
- **Tipografías:** Geist (títulos y texto) / Geist Mono (cejas y datos)
- **Decisiones clave:**
  - Secuencias renderizadas en Blender Cycles con la GPU local. Son modelos procedurales ajustados en la v2 a las proporciones reales (meseta de cámaras de lado a lado del iPhone 17 Pro, ventana de vidrio esmerilado con logo, AirPods Pro de tallo corto, Watch de aluminio con corona estriada, bisel negro y correas con conector y pasador), con estudio de luz suave más recortes traseros y el fondo empatado con la página.
  - Fotos de escena y de catálogo generadas con IA.
  - Fondos que alternan entre oscuro y claro, con la barra de navegación cambiando de tema en cada sección.

## Stack
- Next.js 16 (App Router, SSG) · React 19 · TypeScript · Tailwind CSS 4
- GSAP (ScrollTrigger) sincronizado con Lenis
- Secuencias de fotogramas WebP en `<canvas>`, cada una con versión horizontal y vertical
- Blender 5 (Cycles) para los renders
- i18n nativo (diccionarios en `messages/`) · Playwright · axe-core · Lighthouse · Vercel

## Funcionalidades
- **Hero:** clip en bucle de 8 s renderizado en Blender (el iPhone gira y pasa de naranja a azul y a plata), en WebM VP9 y MP4 H.264, horizontal y vertical. El póster WebP es la imagen LCP y el video se pide tras la carga; con movimiento reducido o ahorro de datos queda el póster. El titular entra por líneas encima.
- **Tres películas con scroll:**

  | Secuencia | Fotogramas |
  |---|---|
  | iPhone 17 Pro | 180 |
  | AirPods Pro 3 | 160 |
  | Apple Watch | 160 |

  Cada una se fija en pantalla, avanza y retrocede con el scroll y muestra rótulos por tramos. La carga es progresiva y empieza a 1,5 pantallas.
- **Selector de color del iPhone:** naranja, azul y plata. Cambia la película completa sin perder el punto del recorrido.
- **Fichas del Watch:** saltan a cada correa (deportiva, tejida, malla milanesa).
- **iPad y Mac:** escenas con escala fijada.
- **Por qué Cénit, destacados y cierre de marca:** al final el punto del logo llena la pantalla de naranja con el contacto.
- **Catálogo** con filtros:
  - categoría
  - precio máximo
  - capacidad

  Los filtros viven en la URL.
- **Ficha de producto** con:
  - galería
  - variantes de capacidad y color, con precio en COP y cuotas
  - productos relacionados, en carrusel en el móvil
- **Carrito local** (localStorage) con cantidades y un contador que salta al añadir. El pedido se envía por WhatsApp con un mensaje en el idioma de la página.
- **Degradación:**
  - Con `prefers-reduced-motion`, o sin JS, se ven el póster y el texto en flujo, sin fijar.
  - En el teléfono, los fotogramas son verticales y más livianos.

## Calidad
- **Pruebas:** 72 pruebas E2E con Playwright, de las que 65 se ejecutan. Corren en Chromium a 1440, 768 y 390 px y en WebKit. Cubren:
  - scroll completo de ida y vuelta por las tres secuencias
  - selector de color y fichas del Watch
  - cambio de idioma y menú móvil
  - reduced-motion
  - catálogo, ficha, carrito y mensaje de WhatsApp
  - 404
  - accesibilidad con axe (WCAG 2.1 AA)
- **Lighthouse móvil** (sitio en vivo):

  | Página | Rendimiento | Accesibilidad | Buenas prácticas | SEO |
  |---|---|---|---|---|
  | Inicio (ES y EN) | 91–93 | 100 | 100 | 100 |
  | Catálogo | 100 | 100 | 100 | 100 |
  | Ficha de producto | 100 | 100 | 100 | 100 |

## Correr en local
```bash
npm install
npm run dev
```

Pruebas: `npm run build && npx playwright test` (levanta `next start` en el puerto 3027).

Los renders se regeneran con `scripts/blender/` y se convierten a WebP con `python scripts/frames.py <nombre> <fondo>`. El clip del hero sale de `scripts/blender/hero.py --render l|p` y se codifica con `python scripts/video_hero.py`. No se usaron créditos de Higgsfield.

## Capturas
| Móvil | Escritorio |
|---|---|
| ![móvil](./docs/captura-movil.png) | ![escritorio](./docs/captura-desktop.png) |

Créditos de modelos, fotos y tipografías en [`CREDITOS.md`](./CREDITOS.md). Cénit no tiene relación con Apple Inc.; iPhone, AirPods, Apple Watch, iPad y Mac son marcas de Apple Inc.
