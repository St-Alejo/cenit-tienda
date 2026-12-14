"use client";

import Link from "next/link";
import { useRef } from "react";
import { getDict, ruta, type Locale } from "@/lib/i18n";
import { ScrollSecuencia } from "@/components/motion/ScrollSecuencia";

// Tramos de la secuencia donde cada correa está puesta, y el punto al que salta la ficha.
const TRAMOS = [
  { rango: "0,0.3", salto: 0.04 },
  { rango: "0.3,0.72", salto: 0.56 },
  { rango: "0.72,1.01", salto: 0.995 },
];

/** Apple Watch: cambio de correa con el scroll; las fichas también llevan a cada correa. */
export function SeccionWatch({ lang }: { lang: Locale }) {
  const t = getDict(lang);
  const ref = useRef<HTMLDivElement>(null);
  const ir = (f: number) => {
    const sec = ref.current?.closest("section");
    const rec = sec?.querySelector<HTMLElement>("[data-seq-recorrido]");
    if (!rec) return;
    const y = rec.getBoundingClientRect().top + scrollY + f * (rec.offsetHeight - innerHeight);
    if (window.__lenis) window.__lenis.scrollTo(y, { duration: 1.4 });
    else scrollTo({ top: y, behavior: "smooth" });
  };
  return (
    <ScrollSecuencia id="watch" testId="seq-watch" base="/seq/watch" recorrido={380} tema="claro" fondo="#ECEBE7" alt={t.watch.poster} ajusteP="ancho" alineaP={0.8} escalaP={0.82} altoMaxP={0.68}>
      <div className="seq-capa" ref={ref}>
        <header className="contenedor watch-cabeza">
          <p className="t-eyebrow text-cenit-hondo">{t.watch.eyebrow}</p>
          <h2 className="t-h1 mt-4 max-w-[13ch]">{t.watch.titulo}</h2>
          <p className="secundario mt-5 max-w-[34ch]">{t.watch.texto}</p>
          <Link href={ruta(lang, "producto", "apple-watch-series-11")} className="boton boton-borde mt-6">
            {t.watch.cta}
          </Link>
        </header>
        <ol className="watch-fichas" data-testid="watch-fichas">
          {t.watch.correas.map((c, i) => (
            <li key={c.nombre} className="watch-ficha" data-rango={TRAMOS[i].rango} data-sale={i < 2 ? "" : undefined}>
              <button type="button" onClick={() => ir(TRAMOS[i].salto)} className="block w-full text-left">
                <span className="watch-barra" aria-hidden="true" />
                <span className="mt-3 block font-medium">{c.nombre}</span>
                <span className="secundario mt-1 block text-sm leading-snug">{c.texto}</span>
              </button>
            </li>
          ))}
        </ol>
      </div>
    </ScrollSecuencia>
  );
}
