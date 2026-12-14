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
    const io = new IntersectionObserver(
      (entradas) => {
        for (const e of entradas)
          if (e.isIntersecting) {
            e.target.classList.add("visto");
            io.unobserve(e.target);
          }
      },
      { rootMargin: "0px 0px -12% 0px" },
    );
    els.forEach((e) => io.observe(e));
    return () => io.disconnect();
  }, [path]);
  return <SmoothScroll />;
}
