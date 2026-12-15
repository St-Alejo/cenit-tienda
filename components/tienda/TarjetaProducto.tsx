"use client";

import Link from "next/link";
import { useState } from "react";
import { getDict, ruta, type Locale } from "@/lib/i18n";
import { cuota, formatoCOP } from "@/lib/precio";
import { precioDesde, type Producto } from "@/lib/productos";

/** Tarjeta con puntos de color que cambian la foto, precio desde y cuota a 24 meses. */
export function TarjetaProducto({
  p,
  lang,
  prioridad = false,
  nivel = "h3",
}: {
  p: Producto;
  lang: Locale;
  prioridad?: boolean;
  /** h2 en el catálogo (va justo bajo el h1); h3 donde la sección ya tiene su h2. */
  nivel?: "h2" | "h3";
}) {
  const Titulo = nivel;
  const t = getDict(lang).tienda;
  const [color, setColor] = useState(p.colores[0]);
  const desde = precioDesde(p);
  const href = `${ruta(lang, "producto", p.slug)}?color=${color.id}`;
  return (
    <article className="tarjeta group relative flex h-full flex-col rounded-[1.75rem] bg-hueso p-5 pb-6" data-testid="tarjeta-producto" data-slug={p.slug}>
      <Link href={href} className="relative block aspect-[4/5] overflow-hidden rounded-[1.25rem] bg-niebla" tabIndex={-1} aria-hidden="true">
        <img
          src={color.img ?? p.img}
          alt=""
          loading={prioridad ? "eager" : "lazy"}
          decoding="async"
          className="absolute inset-0 size-full object-cover transition-transform duration-[1.2s] ease-[var(--ease-cenit)] group-hover:scale-[1.04]"
        />
        {p.nuevo && <span className="absolute left-4 top-4 rounded-full bg-tinta px-2.5 py-1 font-mono text-[0.65rem] uppercase tracking-wider text-hueso">{t.nuevo}</span>}
      </Link>
      {p.colores.length > 1 && (
        <div className="mt-4 flex gap-2" role="radiogroup" aria-label={`${p.nombre}: color`}>
          {p.colores.map((c) => (
            <button
              key={c.id}
              type="button"
              role="radio"
              aria-checked={color.id === c.id}
              aria-label={c.nombre[lang]}
              title={c.nombre[lang]}
              onClick={() => setColor(c)}
              className={`size-4 rounded-full ring-offset-2 ring-offset-hueso transition-shadow ${color.id === c.id ? "ring-1 ring-tinta" : "ring-1 ring-tinta/10"}`}
              style={{ background: c.hex }}
            />
          ))}
        </div>
      )}
      <Titulo className="mt-4 text-lg font-semibold tracking-[-0.02em]">
        <Link href={href} className="after:absolute after:inset-0 after:content-['']">
          {p.nombre}
        </Link>
      </Titulo>
      <p className="secundario mt-1 line-clamp-2 text-sm">{p.lema[lang]}</p>
      <p className="mt-auto pt-5">
        <span className="secundario text-xs">{t.desde} </span>
        <span className="font-semibold tabular-nums">{formatoCOP(desde, lang)}</span>
        <span className="secundario block text-xs">
          {t.cuotas.replace("{n}", "24").replace("{valor}", formatoCOP(cuota(desde), lang))}
        </span>
      </p>
    </article>
  );
}
