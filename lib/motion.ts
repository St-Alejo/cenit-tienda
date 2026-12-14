"use client";

import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { SplitText } from "gsap/SplitText";
import { Flip } from "gsap/Flip";
import { CustomEase } from "gsap/CustomEase";

let registrado = false;

export function registrarGsap() {
  if (registrado || typeof window === "undefined") return;
  gsap.registerPlugin(ScrollTrigger, SplitText, Flip, CustomEase);
  CustomEase.create("calma", "0.6,0.06,0.04,1");
  CustomEase.create("telon", "M0,0 C0.36,0 0.46,0.14 0.5,0.5 0.54,0.86 0.64,1 1,1");
  CustomEase.create("hover", "0.62,0.05,0,1");
  CustomEase.create("sf", "0.6,0.08,0.02,0.99");
  ScrollTrigger.config({ ignoreMobileResize: true });
  gsap.defaults({ ease: "calma", duration: 1 });
  registrado = true;
}

export const dur = { corta: 0.4, base: 1, reveal: 1.4, telon: 1.6, lenta: 2.4 } as const;

/** Media queries de movimiento compartidas por todas las escenas. */
export const mq = {
  movimiento: "(prefers-reduced-motion: no-preference)",
  escritorio: "(prefers-reduced-motion: no-preference) and (min-width: 1024px) and (orientation: landscape)",
  movil: "(prefers-reduced-motion: no-preference) and (max-width: 1023px), (prefers-reduced-motion: no-preference) and (orientation: portrait)",
} as const;

export const hayMovimiento = () =>
  typeof window !== "undefined" && !window.matchMedia("(prefers-reduced-motion: reduce)").matches;

export { gsap, ScrollTrigger, SplitText, Flip };
