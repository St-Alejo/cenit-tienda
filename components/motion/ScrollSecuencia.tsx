"use client";

import { useEffect, useRef, type ReactNode } from "react";
import { Secuencia } from "@/lib/secuencia";

export interface Variante {
  id: string;
  base: string;
}

interface Props {
  id?: string;
  /** Carpeta de la secuencia por defecto (manifest.json, poster*.webp, final*.webp, l/, p/). */
  base: string;
  /** Recorrido del pin en vh (alto total del tramo). */
  recorrido?: number;
  tema?: "claro" | "oscuro";
  fondo: string;
  alt: string;
  /** Primera secuencia tras el hero: el póster carga sin diferir para que nunca se vea el fondo vacío. */
  prioridad?: boolean;
  /** Variante activa (p. ej. color). Si cambia, se carga esa secuencia y se cruza. */
  variante?: string;
  variantes?: Variante[];
  className?: string;
  /** Contenido encima del lienzo: elementos con `data-rango="desde,hasta"` reciben --v (0..1). */
  children?: ReactNode;
  testId?: string;
  /** En vertical: «ancho» encaja el fotograma a lo ancho (sin recortar el producto). */
  ajusteP?: "cover" | "ancho";
  /** Posición vertical (0..1) del fotograma cuando `ajusteP` es «ancho». */
  alineaP?: number;
  /** Escala (≤1) del fotograma en vertical con «ancho». */
  escalaP?: number;
  /** Alto máximo (fracción de la pantalla) del fotograma en vertical con «ancho». */
  altoMaxP?: number;
}

const suave = (x: number) => x * x * (3 - 2 * x);

/**
 * Lienzo fijo que avanza con el scroll en ambos sentidos.
 * - Descarga cuando el tramo estÃ¡ a 1,5 pantallas (no en la carga inicial).
 * - El Ã­ndice pintado persigue al del scroll con una interpolaciÃ³n (sensaciÃ³n de Â«scrubÂ» suave).
 * - Cada hijo con `data-rango` recibe `--v` (entrada, sostÃ©n y salida si lleva `data-sale`).
 * - Sin JS o con reduced-motion: se ve el fotograma final y el texto en flujo normal.
 */
export function ScrollSecuencia({
  id,
  base,
  recorrido = 400,
  tema = "oscuro",
  fondo,
  alt,
  prioridad = false,
  variante,
  variantes,
  className = "",
  children,
  testId,
  ajusteP = "cover",
  alineaP = 0.5,
  escalaP = 1,
  altoMaxP = 1,
}: Props) {
  const raiz = useRef<HTMLElement>(null);
  const lienzo = useRef<HTMLCanvasElement>(null);
  const seq = useRef<Secuencia | null>(null);
  const estado = useRef({ objetivo: 0, actual: 0, visible: false, iniciado: false });
  const baseActiva = variantes?.find((v) => v.id === variante)?.base ?? base;
  const baseRef = useRef(baseActiva);

  // Crea (o recrea al cambiar de variante) la secuencia sobre el mismo lienzo.
  const montar = async (b: string) => {
    const c = lienzo.current;
    const r = raiz.current;
    if (!c || !r) return;
    const nueva = new Secuencia(c, b);
    nueva.ajusteP = ajusteP;
    nueva.alineaP = alineaP;
    nueva.escalaP = escalaP;
    nueva.altoMaxP = altoMaxP;
    nueva.onProgreso = (listos) => {
      if (listos === 1 && seq.current === nueva) r.dataset.listo = "";
      r.style.setProperty("--carga", String(listos / nueva.total));
    };
    nueva.onFallo = () => r.setAttribute("data-fallo", "");
    if (!(await nueva.preparar())) return;
    const vieja = seq.current;
    seq.current = nueva;
    vieja?.destruir();
    nueva.pintar(estado.current.actual * (nueva.total - 1), true);
    r.dataset.total = String(nueva.total);
    void nueva.cargar();
  };

  useEffect(() => {
    const r = raiz.current;
    if (!r) return;
    const mov = document.documentElement.classList.contains("mov");
    if (!mov) return;
    const recorridoEl = r.querySelector<HTMLElement>("[data-seq-recorrido]")!;
    const rangos = Array.from(r.querySelectorAll<HTMLElement>("[data-rango]")).map((el) => {
      const [a, b] = (el.dataset.rango ?? "0,1").split(",").map(Number);
      return { el, a, b, sale: el.hasAttribute("data-sale") };
    });

    const io = new IntersectionObserver(
      ([e]) => {
        estado.current.visible = e.isIntersecting;
        if (e.isIntersecting && !estado.current.iniciado) {
          estado.current.iniciado = true;
          void montar(baseRef.current);
        }
      },
      { rootMargin: "150% 0px 150% 0px" },
    );
    io.observe(r);

    const progreso = () => {
      const rect = recorridoEl.getBoundingClientRect();
      const total = rect.height - innerHeight;
      return total > 0 ? Math.min(1, Math.max(0, -rect.top / total)) : 0;
    };

    let raf = 0;
    let ultimo = -1;
    const bucle = () => {
      raf = requestAnimationFrame(bucle);
      if (!estado.current.visible) return;
      const p = progreso();
      const s = estado.current;
      s.objetivo = p;
      s.actual += (s.objetivo - s.actual) * 0.16;
      if (Math.abs(s.objetivo - s.actual) < 0.0004) s.actual = s.objetivo;
      if (s.actual === ultimo) return;
      ultimo = s.actual;
      r.style.setProperty("--p", s.actual.toFixed(4));
      const q = seq.current;
      if (q?.total) {
        const i = q.pintar(s.actual * (q.total - 1));
        r.dataset.fotograma = String(i);
      }
      for (const { el, a, b, sale } of rangos) {
        const largo = b - a;
        const borde = Math.min(0.08, largo / 3);
        const e = suave(Math.min(1, Math.max(0, (s.actual - a) / borde)));
        const x = sale ? suave(Math.min(1, Math.max(0, (s.actual - (b - borde)) / borde))) : 0;
        const v = e * (1 - x);
        el.style.setProperty("--v", v.toFixed(3));
        el.style.setProperty("--e", e.toFixed(3));
        el.style.setProperty("--s", x.toFixed(3));
        el.toggleAttribute("data-activo", v > 0.5);
      }
    };
    raf = requestAnimationFrame(bucle);

    let t: ReturnType<typeof setTimeout>;
    const redimensionar = () => {
      clearTimeout(t);
      t = setTimeout(() => seq.current?.medir(), 120);
    };
    addEventListener("resize", redimensionar);
    return () => {
      cancelAnimationFrame(raf);
      io.disconnect();
      removeEventListener("resize", redimensionar);
      clearTimeout(t);
      seq.current?.destruir();
      seq.current = null;
      estado.current.iniciado = false;
    };
  }, []);

  // Cambio de variante (color): carga la otra secuencia y la cruza sin vaciar el lienzo.
  useEffect(() => {
    if (baseRef.current === baseActiva) return;
    baseRef.current = baseActiva;
    if (estado.current.iniciado) void montar(baseActiva);
  }, [baseActiva]);

  return (
    <section
      id={id}
      ref={raiz}
      data-tema={tema}
      data-testid={testId}
      data-secuencia={baseActiva}
      data-ajuste-p={ajusteP}
      className={`seq ${tema === "oscuro" ? "oscuro" : ""} ${className}`}
      style={{ background: fondo, ["--recorrido" as string]: `${recorrido}vh`, ["--alinea-p" as string]: `${alineaP * 100}%`, ["--escala-p" as string]: escalaP }}
    >
      <div className="seq-recorrido" data-seq-recorrido="">
        <div className="seq-escena">
          <picture>
            <source media="(max-width: 767px), (orientation: portrait)" srcSet={`${base}/poster-p.webp`} />
            <img src={`${base}/poster.webp`} alt={alt} className="seq-poster seq-poster-inicio" decoding="async" loading={prioridad ? "eager" : "lazy"} />
          </picture>
          <picture>
            <source media="(max-width: 767px), (orientation: portrait)" srcSet={`${base}/final-p.webp`} />
            <img src={`${base}/final.webp`} alt="" aria-hidden="true" className="seq-poster seq-poster-final" decoding="async" loading="lazy" />
          </picture>
          <canvas ref={lienzo} className="seq-lienzo" aria-hidden="true" data-testid={testId ? `${testId}-lienzo` : undefined} />
          {children}
        </div>
      </div>
    </section>
  );
}
