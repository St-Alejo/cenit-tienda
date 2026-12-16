"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { getDict, ruta, type Locale } from "@/lib/i18n";
import { agregar } from "@/lib/carrito";
import { cuota, formatoCOP } from "@/lib/precio";
import type { Producto } from "@/lib/productos";
import { CREDITOS } from "@/lib/creditos";
import { enlaceWhatsApp, plantilla } from "@/lib/whatsapp";

export function DetalleProducto({ p, lang }: { p: Producto; lang: Locale }) {
  const d = getDict(lang);
  const t = d.producto;
  const [color, setColor] = useState(p.colores[0]);
  const [opcion, setOpcion] = useState(p.opciones[0]);
  const [foto, setFoto] = useState(0);
  const [agregado, setAgregado] = useState(false);

  // ?color= desde la tarjeta del catálogo.
  useEffect(() => {
    const c = new URLSearchParams(location.search).get("color");
    const hallado = p.colores.find((x) => x.id === c);
    // eslint-disable-next-line react-hooks/set-state-in-effect -- sincroniza con la URL una sola vez
    if (hallado) setColor(hallado);
  }, [p]);

  const galeria = Array.from(new Set([color.img ?? p.img, ...p.galeria]));
  const credito = CREDITOS[galeria[foto] ?? ""];
  const variante = [p.colores.length > 1 ? color.nombre[lang] : null, p.opciones.length > 1 ? opcion.etiqueta : null].filter(Boolean).join(" · ");
  const mensaje = plantilla(t.mensaje, { producto: p.nombre, variante: variante || p.opciones[0].etiqueta, precio: formatoCOP(opcion.precio, lang) });
  const etiquetaOpcion = p.opciones.some((o) => o.gb > 0) ? t.capacidad : t.opcion;

  const alAgregar = () => {
    agregar({ slug: p.slug, color: color.id, opcion: opcion.id });
    setAgregado(true);
    setTimeout(() => setAgregado(false), 2200);
  };

  return (
    <div className="contenedor grid gap-10 pb-24 pt-24 md:pt-32 lg:grid-cols-[1.25fr_1fr] lg:gap-16">
      <div className="lg:sticky lg:top-20 lg:self-start">
        <Link href={ruta(lang, "catalogo")} className="enlace secundario text-sm">
          ← {t.volver}
        </Link>
        <div className="relative mt-4 aspect-[4/5] overflow-hidden rounded-[2rem] bg-niebla" data-testid="galeria">
          {galeria.map((src, i) => (
            <img
              key={src}
              src={src}
              alt={i === foto ? `${p.nombre} · ${color.nombre[lang]}` : ""}
              aria-hidden={i !== foto}
              className={`absolute inset-0 size-full object-cover transition-[opacity,transform] duration-700 ease-[var(--ease-cenit)] ${
                i === foto ? "opacity-100" : "scale-[0.97] opacity-0"
              }`}
              decoding="async"
            />
          ))}
        </div>
        {galeria.length > 1 && (
          <div className="mt-3 flex gap-2">
            {galeria.map((src, i) => (
              <button
                key={src}
                type="button"
                onClick={() => setFoto(i)}
                aria-label={`${i + 1} / ${galeria.length}`}
                aria-current={i === foto}
                className={`size-16 overflow-hidden rounded-xl bg-niebla transition-shadow ${i === foto ? "ring-1 ring-tinta" : ""}`}
              >
                <img src={src} alt="" className="size-full object-cover" />
              </button>
            ))}
          </div>
        )}
        {credito && (
          <p className="secundario mt-3 text-xs" data-testid="credito-foto">
            {credito.generada ? t.imagenIa : t.fotoDe}{" "}
            <a href={credito.fuente} target="_blank" rel="noopener noreferrer" className="enlace">
              {credito.autor}
            </a>{" "}
            · Wikimedia Commons ·{" "}
            <a href={credito.licenciaUrl} target="_blank" rel="noopener noreferrer license" className="enlace">
              {credito.licencia}
            </a>
            {credito.licencia.startsWith("CC BY") && !credito.generada && ` · ${t.fotoAdaptada}`}
            {credito.ia && ` · ${t.fotoCorrea}`}
            {credito.limpia && ` · ${t.fotoLimpia}`}
          </p>
        )}
      </div>

      <div>
        {p.nuevo && <p className="t-eyebrow text-cenit-hondo">{d.tienda.nuevo}</p>}
        <h1 className="t-h1 mt-2">{p.nombre}</h1>
        <p className="t-lead mt-4">{p.lema[lang]}</p>
        <p className="secundario mt-4 leading-relaxed">{p.descripcion[lang]}</p>

        <p className="mt-8" data-testid="precio">
          <span className="text-3xl font-semibold tracking-[-0.03em] tabular-nums">{formatoCOP(opcion.precio, lang)}</span>
          <span className="secundario mt-1 block text-sm">
            {d.tienda.cuotas.replace("{n}", "24").replace("{valor}", formatoCOP(cuota(opcion.precio), lang))}
          </span>
        </p>

        {p.colores.length > 1 && (
          <fieldset className="mt-8">
            <legend className="text-sm font-medium">
              {t.color}: <span className="secundario font-normal">{color.nombre[lang]}</span>
            </legend>
            <div className="mt-3 flex flex-wrap gap-3">
              {p.colores.map((c) => (
                <label key={c.id} className="cursor-pointer" title={c.nombre[lang]}>
                  <input
                    type="radio"
                    name="color"
                    className="peer sr-only"
                    checked={color.id === c.id}
                    onChange={() => {
                      setColor(c);
                      setFoto(0);
                    }}
                  />
                  <span
                    className="block size-9 rounded-full ring-1 ring-tinta/15 ring-offset-[3px] ring-offset-hueso transition-shadow peer-checked:ring-2 peer-checked:ring-tinta peer-focus-visible:outline peer-focus-visible:outline-2 peer-focus-visible:outline-cenit"
                    style={{ background: c.hex }}
                  />
                  <span className="sr-only">{c.nombre[lang]}</span>
                </label>
              ))}
            </div>
          </fieldset>
        )}

        {p.opciones.length > 1 && (
          <fieldset className="mt-8">
            <legend className="text-sm font-medium">{etiquetaOpcion}</legend>
            <div className="mt-3 grid grid-cols-2 gap-2 sm:grid-cols-3" data-testid="opciones">
              {p.opciones.map((o) => (
                <label key={o.id} className="cursor-pointer">
                  <input type="radio" name="opcion" className="peer sr-only" checked={opcion.id === o.id} onChange={() => setOpcion(o)} />
                  <span className="flex flex-col rounded-2xl px-4 py-3 ring-1 ring-tinta/15 transition-shadow peer-checked:ring-2 peer-checked:ring-tinta peer-focus-visible:outline peer-focus-visible:outline-2 peer-focus-visible:outline-cenit">
                    <span className="font-medium">{o.etiqueta}</span>
                    <span className="secundario text-xs tabular-nums">{formatoCOP(o.precio, lang)}</span>
                  </span>
                </label>
              ))}
            </div>
          </fieldset>
        )}

        <div className="mt-8 flex flex-col gap-3 sm:flex-row">
          <button type="button" onClick={alAgregar} className="boton boton-primario flex-1" data-testid="agregar">
            {agregado ? `✓ ${t.agregado}` : t.agregar}
          </button>
          <a href={enlaceWhatsApp(mensaje)} target="_blank" rel="noopener noreferrer" className="boton boton-whatsapp flex-1" data-testid="pedir-whatsapp">
            {t.pedirYa}
          </a>
        </div>
        <p className="sr-only" aria-live="polite">
          {agregado ? t.agregado : ""}
        </p>
        <ul className="secundario mt-6 space-y-1.5 text-sm">
          {t.incluye.map((x) => (
            <li key={x} className="flex gap-2">
              <span className="text-cenit-hondo">✓</span>
              {x}
            </li>
          ))}
        </ul>

        <h2 className="t-eyebrow secundario mt-12">{t.especificaciones}</h2>
        <dl className="mt-4 divide-y divide-tinta/10 border-y border-tinta/10">
          {p.specs[lang].map(([k, v]) => (
            <div key={k} className="grid grid-cols-[9rem_1fr] gap-4 py-3 text-sm">
              <dt className="secundario">{k}</dt>
              <dd>{v}</dd>
            </div>
          ))}
        </dl>
      </div>
    </div>
  );
}
