"use client";

import { useEffect, useRef, useState } from "react";

const VERTICAL = "(max-width: 767px), (orientation: portrait)";

/**
 * Clip en bucle del hero (render propio de Blender). El póster es el primer fotograma y es la
 * imagen LCP; el video se pide cuando la página ya cargó, solo con movimiento activado y sin ahorro
 * de datos, y aparece con un fundido cuando empieza a reproducirse.
 */
export function HeroVideo({ alt }: { alt: string }) {
  const ref = useRef<HTMLVideoElement>(null);
  const [listo, setListo] = useState(false);

  useEffect(() => {
    const v = ref.current;
    if (!v || !document.documentElement.classList.contains("mov")) return;
    const conexion = (navigator as Navigator & { connection?: { saveData?: boolean } }).connection;
    if (conexion?.saveData) return;
    let cancelado = false;
    const cargar = () => {
      if (cancelado) return;
      const sufijo = matchMedia(VERTICAL).matches ? "-p" : "";
      for (const [tipo, ext] of [
        ["video/webm", "webm"],
        ["video/mp4", "mp4"],
      ]) {
        const s = document.createElement("source");
        s.src = `/video/hero${sufijo}.${ext}`;
        s.type = tipo;
        v.appendChild(s);
      }
      v.load();
      v.play().catch(() => {});
    };
    const tras = () => ("requestIdleCallback" in window ? requestIdleCallback(cargar, { timeout: 1500 }) : setTimeout(cargar, 300));
    if (document.readyState === "complete") tras();
    else window.addEventListener("load", tras, { once: true });
    return () => {
      cancelado = true;
      window.removeEventListener("load", tras);
    };
  }, []);

  return (
    <div className="hero-medio" data-video={listo ? "" : undefined}>
      <picture>
        <source media={VERTICAL} srcSet="/img/hero-p.webp" />
        <img src="/img/hero.webp" alt={alt} className="hero-img" fetchPriority="high" decoding="async" />
      </picture>
      <video
        ref={ref}
        className="hero-video"
        muted
        loop
        playsInline
        preload="none"
        aria-hidden="true"
        tabIndex={-1}
        onPlaying={() => setListo(true)}
        data-testid="hero-video"
      />
    </div>
  );
}
