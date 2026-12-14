"use client";

import { useEffect, useRef, type CSSProperties, type ReactNode } from "react";

/**
 * Escribe `--p` (0..1) en el elemento según cuánto se ha recorrido:
 * - modo "pin": de que el tope toca arriba a que el fondo toca abajo (para tramos sticky).
 * - modo "paso": de que el elemento entra por abajo a que sale por arriba.
 * El CSS de cada sección decide qué hace con `--p`. Sin movimiento, `--p` queda en 1.
 */
export function Progreso({
  as: Tag = "div",
  modo = "paso",
  className,
  style,
  children,
  ...resto
}: {
  as?: "div" | "section" | "header";
  modo?: "pin" | "paso";
  className?: string;
  style?: CSSProperties;
  children?: ReactNode;
} & Record<`data-${string}`, string | undefined> & { id?: string }) {
  const ref = useRef<HTMLElement>(null);
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    if (!document.documentElement.classList.contains("mov")) {
      el.style.setProperty("--p", "1");
      return;
    }
    let raf = 0;
    let visible = false;
    let ultimo = -1;
    const medir = () => {
      raf = 0;
      if (!visible) return;
      const r = el.getBoundingClientRect();
      const h = innerHeight;
      const p = modo === "pin" ? -r.top / Math.max(1, r.height - h) : (h - r.top) / (h + r.height);
      const v = Math.min(1, Math.max(0, p));
      if (Math.abs(v - ultimo) < 0.0005) return;
      ultimo = v;
      el.style.setProperty("--p", v.toFixed(4));
    };
    const pedir = () => {
      if (!raf) raf = requestAnimationFrame(medir);
    };
    const io = new IntersectionObserver(([e]) => {
      visible = e.isIntersecting;
      pedir();
    });
    io.observe(el);
    addEventListener("scroll", pedir, { passive: true });
    addEventListener("resize", pedir);
    return () => {
      io.disconnect();
      removeEventListener("scroll", pedir);
      removeEventListener("resize", pedir);
      cancelAnimationFrame(raf);
    };
  }, [modo]);
  return (
    <Tag ref={ref as never} className={className} style={style} {...resto}>
      {children}
    </Tag>
  );
}
