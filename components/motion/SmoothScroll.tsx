"use client";

import { useEffect } from "react";
import Lenis from "lenis";
import { gsap, hayMovimiento, registrarGsap, ScrollTrigger } from "@/lib/motion";

declare global {
  interface Window {
    __lenis?: Lenis;
  }
}

/** Lenis movido por el ticker de GSAP. Desactivado con reduced-motion; en tÃ¡ctil, scroll nativo. */
export function SmoothScroll() {
  useEffect(() => {
    registrarGsap();
    // Restaura la posiciÃ³n aproximada tras cambiar de idioma.
    let fraccion: number | null = null;
    try {
      const v = sessionStorage.getItem("cenit-scroll");
      if (v) fraccion = Number(v);
      sessionStorage.removeItem("cenit-scroll");
    } catch {}

    let lenis: Lenis | undefined;
    let tick: ((t: number) => void) | undefined;
    if (hayMovimiento()) {
      lenis = new Lenis({ wheelMultiplier: 0.6, duration: 1.05, autoRaf: false, syncTouch: false });
      window.__lenis = lenis;
      lenis.on("scroll", ScrollTrigger.update);
      tick = (t: number) => lenis!.raf(t * 1000);
      gsap.ticker.add(tick);
      gsap.ticker.lagSmoothing(0);
    }

    if (fraccion !== null && fraccion > 0) {
      const ir = () => {
        const h = document.documentElement.scrollHeight - innerHeight;
        const y = Math.round(h * fraccion!);
        if (lenis) lenis.scrollTo(y, { immediate: true, force: true });
        else window.scrollTo(0, y);
        ScrollTrigger.refresh();
      };
      // Espera a que las escenas fijen sus alturas.
      setTimeout(ir, 450);
    }

    return () => {
      if (tick) gsap.ticker.remove(tick);
      lenis?.destroy();
      delete window.__lenis;
    };
  }, []);
  return null;
}
