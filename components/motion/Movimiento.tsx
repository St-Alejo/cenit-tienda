"use client";

import { useEffect } from "react";
import { usePathname } from "next/navigation";
import { SmoothScroll } from "./SmoothScroll";

/**
 * Reveals por IntersectionObserver (clase `.revela` → `.visto`) y Lenis.
 * No depende de GSAP: las coreografías con scroll viven en cada sección.
 */
export function Movimiento() {
  const path = usePathname();
  useEffect(() => {
    const els = document.querySelectorAll<HTMLElement>(".revela:not(.visto)");
    if (!document.documentElement.classList.contains("mov")) {
      els.forEach((e) => e.classList.add("visto"));
      return;
    }
    // Un `.revela` dentro de `.linea` (overflow: clip) arranca desplazado fuera de su caja
    // y el observador lo vería recortado del todo: se observa la línea en su lugar.
    const objetivo = new Map<Element, HTMLElement>();
    const io = new IntersectionObserver(
      (entradas) => {
        for (const e of entradas)
          if (e.isIntersecting) {
            (objetivo.get(e.target) ?? (e.target as HTMLElement)).classList.add("visto");
            io.unobserve(e.target);
          }
      },
      { rootMargin: "0px 0px -12% 0px" },
    );
    els.forEach((e) => {
      const caja = e.parentElement?.classList.contains("linea") ? e.parentElement : e;
      objetivo.set(caja, e);
      io.observe(caja);
    });
    return () => io.disconnect();
  }, [path]);
  return <SmoothScroll />;
}
