"use client";

import Link from "next/link";
import { useState } from "react";
import { getDict, ruta, type Locale } from "@/lib/i18n";
import { porSlug } from "@/lib/productos";
import { ScrollSecuencia } from "@/components/motion/ScrollSecuencia";

/** Clip v3 desde el 3/4 limpio: perfil (~36 %) → espalda en 3/4 (~64 %) → acercamiento a las cámaras. */
const RANGOS = ["0.03,0.3", "0.3,0.5", "0.5,0.78", "0.78,0.99"];
/** Lado de cada ficha: la 03 va a la derecha porque el primer plano de las lentes cae a la izquierda. */
const LADOS = ["iphone-paso-i", "iphone-paso-d", "iphone-paso-d", "iphone-paso-i"];

/** iPhone 17 Pro: giro completo, acercamiento a las cÃ¡maras y selector de color. */
export function SeccionIphone({ lang, colores }: { lang: Locale; colores: string[] }) {
  const t = getDict(lang);
  const pro = porSlug("iphone-17-pro")!;
  const disponibles = pro.colores.filter((c) => colores.includes(c.id));
  const [color, setColor] = useState(disponibles[0]?.id ?? "naranja");
  return (
    <ScrollSecuencia
      id="iphone"
      testId="seq-iphone"
      base={`/seq/iphone-${disponibles[0]?.id ?? "naranja"}`}
      variante={color}
      variantes={disponibles.map((c) => ({ id: c.id, base: `/seq/iphone-${c.id}` }))}
      recorrido={460}
      tema="oscuro"
      fondo="#0A0A0B"
      alt={t.iphone.poster}
      prioridad
    >
      <div className="seq-capa">
        <header className="contenedor seq-cabeza paso" data-rango="-1,0.13" data-sale="">
          <p className="t-eyebrow text-cenit">{t.iphone.eyebrow}</p>
          <h2 className="t-h1 mt-4 max-w-[14ch] md:max-w-[8ch]">{t.iphone.titulo}</h2>
        </header>
        {t.iphone.pasos.map((p, i) => (
          <article
            key={p.titulo}
            className={`iphone-paso paso ${LADOS[i]}`}
            data-rango={RANGOS[i]}
            data-sale={i < 3 ? "" : undefined}
            data-testid={`iphone-paso-${i}`}
          >
            <span className="font-mono text-xs text-cenit">0{i + 1}</span>
            <h3 className="t-h3 mt-3">{p.titulo}</h3>
            <p className="secundario mt-3 leading-relaxed">{p.texto}</p>
            {i === 2 && (
              <dl className="mt-6 grid grid-cols-3 gap-4 border-t border-white/15 pt-5">
                {t.iphone.cifras.map((c) => (
                  <div key={c.texto}>
                    <dt className="sr-only">{c.texto}</dt>
                    <dd>
                      <span className="text-3xl font-semibold tracking-[-0.04em]">
                        {c.valor}
                        <span className="text-base text-ceniza">{c.unidad}</span>
                      </span>
                      <span className="secundario mt-1 block text-xs">{c.texto}</span>
                    </dd>
                  </div>
                ))}
              </dl>
            )}
            {i === 3 && (
              <Link href={ruta(lang, "producto", pro.slug)} className="boton boton-primario mt-6">
                {t.iphone.cta}
              </Link>
            )}
          </article>
        ))}
        {disponibles.length > 1 && (
          <fieldset className="iphone-colores" data-testid="selector-color-iphone">
            <legend className="sr-only">{t.iphone.colores}</legend>
            {disponibles.map((c) => (
              <label key={c.id} className="iphone-color" title={c.nombre[lang]}>
                <input
                  type="radio"
                  name="color-iphone"
                  value={c.id}
                  checked={color === c.id}
                  onChange={() => setColor(c.id)}
                  className="sr-only"
                />
                <span className="iphone-muestra" style={{ background: c.hex }} />
                <span className="sr-only">{c.nombre[lang]}</span>
              </label>
            ))}
            <span className="ml-1 min-w-[9ch] text-xs text-ceniza" aria-live="polite">
              {disponibles.find((c) => c.id === color)?.nombre[lang]}
            </span>
          </fieldset>
        )}
      </div>
    </ScrollSecuencia>
  );
}
