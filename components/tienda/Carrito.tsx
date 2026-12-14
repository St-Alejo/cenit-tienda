"use client";

import Link from "next/link";
import { getDict, ruta, type Locale } from "@/lib/i18n";
import { cambiar, useCarrito, vaciar } from "@/lib/carrito";
import { formatoCOP } from "@/lib/precio";
import { porSlug } from "@/lib/productos";
import { enlaceWhatsApp } from "@/lib/whatsapp";

export function Carrito({ lang }: { lang: Locale }) {
  const t = getDict(lang).carrito;
  const lineas = useCarrito();
  const filas = lineas
    .map((l) => {
      const p = porSlug(l.slug);
      const o = p?.opciones.find((x) => x.id === l.opcion);
      const c = p?.colores.find((x) => x.id === l.color);
      return p && o && c ? { l, p, o, c, total: o.precio * l.cantidad } : null;
    })
    .filter((x) => x !== null);
  const total = filas.reduce((s, f) => s + f.total, 0);
  const mensaje = [
    t.mensajeInicio,
    ...filas.map((f) => `• ${f.l.cantidad} × ${f.p.nombre} · ${[f.p.colores.length > 1 ? f.c.nombre[lang] : null, f.o.etiqueta].filter(Boolean).join(" · ")} · ${formatoCOP(f.total, lang)}`),
    t.mensajeTotal.replace("{total}", formatoCOP(total, lang)),
  ].join("\n");

  if (!filas.length)
    return (
      <div className="py-20" data-testid="carrito-vacio">
        <p className="t-h3">{t.vacio}</p>
        <Link href={ruta(lang, "catalogo")} className="boton boton-primario mt-6">
          {t.explorar}
        </Link>
      </div>
    );

  return (
    <div className="grid gap-10 pb-24 lg:grid-cols-[1.6fr_1fr]">
      <ul className="divide-y divide-tinta/10 border-y border-tinta/10" data-testid="lineas-carrito">
        {filas.map(({ l, p, o, c, total: sub }) => (
          <li key={`${l.slug}-${l.color}-${l.opcion}`} className="flex gap-5 py-6">
            <img src={c.img ?? p.img} alt="" className="size-24 shrink-0 rounded-2xl bg-niebla object-contain p-2" />
            <div className="flex flex-1 flex-col gap-1">
              <Link href={ruta(lang, "producto", p.slug)} className="font-semibold">
                {p.nombre}
              </Link>
              <p className="secundario text-sm">{[p.colores.length > 1 ? c.nombre[lang] : null, o.etiqueta].filter(Boolean).join(" · ")}</p>
              <div className="mt-auto flex items-center gap-4 pt-2">
                <label className="flex items-center gap-2 text-sm">
                  <span className="secundario">{t.cantidad}</span>
                  <select
                    value={l.cantidad}
                    onChange={(e) => cambiar(l, Number(e.target.value))}
                    className="select py-1"
                    data-testid="cantidad"
                  >
                    {Array.from({ length: 9 }, (_, i) => i + 1).map((n) => (
                      <option key={n} value={n}>
                        {n}
                      </option>
                    ))}
                  </select>
                </label>
                <button type="button" onClick={() => cambiar(l, 0)} className="enlace secundario text-sm">
                  {t.quitar}
                </button>
              </div>
            </div>
            <p className="font-semibold tabular-nums">{formatoCOP(sub, lang)}</p>
          </li>
        ))}
      </ul>
      <aside className="self-start rounded-[1.75rem] bg-niebla p-7 lg:sticky lg:top-20">
        <p className="flex items-baseline justify-between">
          <span className="secundario">{t.subtotal}</span>
          <span className="text-2xl font-semibold tabular-nums" data-testid="total-carrito">
            {formatoCOP(total, lang)}
          </span>
        </p>
        <p className="secundario mt-4 text-sm leading-relaxed">{t.nota}</p>
        <a href={enlaceWhatsApp(mensaje)} target="_blank" rel="noopener noreferrer" className="boton boton-whatsapp mt-6 w-full" data-testid="enviar-pedido">
          {t.enviar}
        </a>
        <button type="button" onClick={vaciar} className="enlace secundario mt-4 text-sm">
          {t.vaciar}
        </button>
      </aside>
    </div>
  );
}
