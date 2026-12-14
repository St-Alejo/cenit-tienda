# Plan: proyecto 27 — tienda de productos Apple con scroll cinematográfico

## Context

Steven quiere un nuevo sitio para el portafolio (`proyectos/27-…`, fila 27 del README raíz): una
tienda colombiana que vende iPhone, AirPods, Apple Watch, iPad y Mac. Debe tener una landing con
animaciones de scroll al nivel de apple.com o mejores:
- AirPods: el estuche se abre, los audífonos salen y giran.
- iPhone: gira y muestra pantalla y cámaras, función por función.
- Apple Watch: cambio de correa animado.

Además, catálogo, ficha de producto y compra por WhatsApp.

Restricciones:
- Higgsfield no se usa.
- Las imágenes salen de ChatGPT y Gemini (Nano Banana) dentro de Chrome, más Codex (gpt-6.3-astra).
- Se ejecuta en una sesión aparte que mejora poco a poco; yo orquesto y verifico.

Decisiones de Steven:
- **Secuencias con Blender + IA:** las rotaciones y aperturas (120–200 fotogramas del mismo
  producto) se renderizan en Cycles con modelos 3D fotorrealistas de licencia libre. La IA hace
  todo lo demás.
- **Marca propia propuesta por Claude:** ni el nombre ni el logo de Apple como marca de la tienda.
  Los productos sí se nombran (es revendedor).

Límite de "clonar", igual que con MDX:
- Se reproduce el lenguaje de movimiento y la composición de apple.com (pins, giros, texto que
  entra, sticky, escala) y se mejora.
- No se copian su código, imágenes, videos, textos ni tipografía SF Pro. Se usa una tipografía
  libre (Inter Tight / Geist), copy propio y renders propios.

## Herramientas y reparto

| Trabajo | Herramienta |
|---|---|
| Secuencias de producto (giro, apertura, correa) | `blender-mcp`: `search_assets`/`import_asset` (Sketchfab/Poly Haven, solo CC0/CC-BY con crédito) → rig de piezas (bisagra de tapa, auriculares, correa) → Cycles en la RTX 4070 → PNG → WebP con el patrón de `frames.py` (scratchpad; copiar a `scripts/` del repo) |
| Fondos, escenas de estilo de vida, banners, capas | ChatGPT (chatgpt.com) y Gemini/Nano Banana (gemini.google.com) en **Claude in Chrome**, con las cuentas de Steven, generando en lote en una sesión y descargando |
| Imágenes extra y variaciones gratis | Codex imagegen (skill `codex-ejecutor`) |
| Prompts | skill `prompts-imagen` (comandos /STUDIO /RIMLIGHT /LUXURY…) + guía de Nano Banana investigada en la fase 0 |
| Composición por capas y parallax | skill `imagen-por-capas` (`scripts/componer.py`) |
| Código en paralelo (catálogo, ficha, carrito WhatsApp, pruebas) | Codex en una copia o worktree, revisado por la sesión |
| Clips cortos de ambiente si hacen falta | skill `generar-video` (LTX local), solo como apoyo |
| Diseño y calidad | skills `design-taste-frontend`, `impeccable`, `frontend-ui-engineering`, `webperf`, `playwright-cli` |

Codex no genera video. "Videos" con Codex significa código (canvas o three.js) o fotogramas.

## Fases (cada una: build verde, verificación visual a 390, 768 y 1440 px, commit en español sin atribución, push)

0. **Investigación y marca**
   - Recorrer apple.com/iphone, /airpods y /watch con Chrome. Grabar GIFs del scroll en
     `research/capturas/` (en .gitignore) y anotar en `research/RESEARCH.md` cada coreografía:
     disparador, pin, duración y easing.
   - Investigar buenas prácticas de prompts para Nano Banana y GPT Image.
   - Proponer la marca: nombre, paleta con contraste AA y tono.
   - Escribir `PLAN.md` con el storyboard de la landing. Secciones:
     hero → iPhone (giro + cámaras + pantalla) → AirPods (apertura) → Watch (correas)
     → iPad y Mac → por qué comprar aquí → catálogo destacado → WhatsApp.
1. **Proyecto base**
   - Next.js (App Router) + TS + Tailwind + GSAP/ScrollTrigger + Lenis, ES/EN.
   - Repo público `St-Alejo/<nombre>` y Vercel conectado al push.
   - Componente `ScrollSequence`: canvas sticky, carga progresiva, versiones vertical y horizontal,
     póster para reduced-motion. Se basa en el de Raíz y Páramo (`components/ScrollSequence*`).
2. **Assets 3D**
   - Por producto: buscar el modelo, revisar la licencia y anotarla en `CREDITOS.md`.
   - Iluminación de estudio y animación de piezas. Render de prueba (Read) y luego la secuencia
     completa en segundo plano.
   - Presupuesto: ≤ 10 MB por secuencia en escritorio, ≤ 5 MB en móvil.
3. **Imágenes IA en Chrome**
   - Hojas de escena por sección.
   - Lote en ChatGPT y otro en Gemini: fondos, estilo de vida en Colombia, texturas, capas
     transparentes.
   - Descargar a `public/img/`, optimizar a WebP y revisar cada una con Read.
4. **Landing**: coreografías por sección con las secuencias.
   - Texto que entra por líneas.
   - Escala con pin.
   - Selector de color de iPhone y de correa de Watch, que cambia la secuencia o capa.
   - Parallax por capas.
   - Microinteracciones.
5. **Tienda**
   - `/catalogo` con filtros (categoría, precio en COP, capacidad).
   - `/producto/[slug]` con galería, variantes y precio.
   - Carrito local y pedido por WhatsApp.
   - Codex puede hacer el catálogo en paralelo.
6. **Calidad**
   - Playwright: scroll completo de ida y vuelta, cambio de idioma, reduced-motion, menú móvil.
   - Lighthouse móvil: rendimiento ≥ 80 y el resto ≥ 90. Medir con la máquina libre.
   - Comparación lado a lado con apple.com y GIF del resultado.
7. **Publicación**
   - README del proyecto con la plantilla `_recursos/plantilla-readme.md`.
   - Fila 27 del README raíz (la edita solo esta sesión orquestadora).
   - Memoria.

## Orquestación

- Lanzar una sesión nueva (Opus 5.5, carpeta `proyectos/27-<nombre>`, sin worktree), con este plan
  como brief y la orden de avanzar fase por fase, publicando tras cada una.
- Esta sesión responde a sus bloqueos y verifica cada push en vivo.
- Si la sesión necesita que Steven inicie sesión en ChatGPT o Gemini en Chrome, se lo pide.
- No se usan créditos de Higgsfield.

## Verificación final (orquestadora)

- Abrir la URL en vivo en el navegador integrado, a 1440 y 390 px.
- Recorrer cada coreografía: que la apertura de AirPods, el giro del iPhone y el cambio de correa
  avancen con el scroll sin saltos.
- Revisar consola, cambio de idioma y catálogo → ficha → WhatsApp.
- Confirmar los commits sin atribución (`git log --format='%an %ae%n%b'`), los créditos de
  licencias 3D en `CREDITOS.md` y la fila 27 en el README raíz.
