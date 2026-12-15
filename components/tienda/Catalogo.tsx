"use client";

import { useEffect, useMemo, useState } from "react";
import { getDict, type Locale } from "@/lib/i18n";
import { formatoCOP } from "@/lib/precio";
import { categorias, precioDesde, productos, type Categoria } from "@/lib/productos";
import { TarjetaProducto } from "./TarjetaProducto";

const TOPES = [2000000, 4000000, 6000000, 8000000, 10000000];
const CAPACIDADES = [128, 256, 512, 1024];
type Orden = "destacados" | "menor" | "mayor";

/** Catálogo filtrable: categoría, precio máximo, capacidad y orden. Los filtros viven en la URL. */
export function Catalogo({ lang }: { lang: Locale }) {
  const t = getDict(lang).tienda;
  const [cat, setCat] = useState<Categoria | "">("");
  const [tope, setTope] = useState(0);
  const [cap, setCap] = useState(0);
  const [orden, setOrden] = useState<Orden>("destacados");

  // Lee los filtros de la URL al montar (enlaces del pie: ?c=watch).
  useEffect(() => {
    const q = new URLSearchParams(location.search);
    const c = q.get("c");
    // eslint-disable-next-line react-hooks/set-state-in-effect -- sincroniza con la URL una sola vez
    if (c && (categorias as string[]).includes(c)) setCat(c as Categoria);
    const p = Number(q.get("max"));
    if (TOPES.includes(p)) setTope(p);
    const g = Number(q.get("gb"));
    if (CAPACIDADES.includes(g)) setCap(g);
    const o = q.get("orden");
    if (o === "menor" || o === "mayor") setOrden(o);
  }, []);

  useEffect(() => {
    const q = new URLSearchParams();
    if (cat) q.set("c", cat);
    if (tope) q.set("max", String(tope));
    if (cap) q.set("gb", String(cap));
    if (orden !== "destacados") q.set("orden", orden);
    const s = q.toString();
    history.replaceState(null, "", `${location.pathname}${s ? `?${s}` : ""}`);
  }, [cat, tope, cap, orden]);

  const lista = useMemo(() => {
    const r = productos.filter(
      (p) =>
        (!cat || p.categoria === cat) &&
        (!tope || precioDesde(p) <= tope) &&
        (!cap || p.opciones.some((o) => o.gb === cap)),
    );
    if (orden === "menor") r.sort((a, b) => precioDesde(a) - precioDesde(b));
    if (orden === "mayor") r.sort((a, b) => precioDesde(b) - precioDesde(a));
    if (orden === "destacados") r.sort((a, b) => Number(!!b.destacado) - Number(!!a.destacado));
    return r;
  }, [cat, tope, cap, orden]);

  const limpiar = () => {
    setCat("");
    setTope(0);
    setCap(0);
    setOrden("destacados");
  };

  const chip = (activo: boolean) =>
    `rounded-full px-4 py-2 text-sm transition-colors ${activo ? "bg-tinta text-hueso" : "bg-hueso text-tinta hover:bg-white"}`;

  return (
    <div className="contenedor pb-24">
      <div role="group" aria-label={t.categoria} className="sin-barra -mx-1 flex gap-2 overflow-x-auto px-1 py-1" data-testid="filtro-categoria">
        <button type="button" aria-pressed={!cat} className={chip(!cat)} onClick={() => setCat("")}>
          {t.todas}
        </button>
        {categorias.map((c) => (
          <button key={c} type="button" aria-pressed={cat === c} className={chip(cat === c)} onClick={() => setCat(c)} data-categoria={c}>
            {t.categorias[c]}
          </button>
        ))}
      </div>

      <div className="mt-6 flex flex-wrap items-end gap-x-6 gap-y-4 border-b border-tinta/10 pb-6">
        <label className="flex flex-col gap-1.5 text-xs">
          <span className="secundario">{t.precio}</span>
          <select value={tope} onChange={(e) => setTope(Number(e.target.value))} className="select" data-testid="filtro-precio">
            <option value={0}>{t.cualquiera}</option>
            {TOPES.map((p) => (
              <option key={p} value={p}>
                {formatoCOP(p, lang)}
              </option>
            ))}
          </select>
        </label>
        <label className="flex flex-col gap-1.5 text-xs">
          <span className="secundario">{t.capacidad}</span>
          <select value={cap} onChange={(e) => setCap(Number(e.target.value))} className="select" data-testid="filtro-capacidad">
            <option value={0}>{t.cualquiera}</option>
            {CAPACIDADES.map((g) => (
              <option key={g} value={g}>
                {g >= 1024 ? `${g / 1024} TB` : `${g} GB`}
              </option>
            ))}
          </select>
        </label>
        <label className="flex flex-col gap-1.5 text-xs">
          <span className="secundario">{t.orden}</span>
          <select value={orden} onChange={(e) => setOrden(e.target.value as Orden)} className="select" data-testid="filtro-orden">
            {(Object.keys(t.ordenes) as Orden[]).map((o) => (
              <option key={o} value={o}>
                {t.ordenes[o]}
              </option>
            ))}
          </select>
        </label>
        <p className="secundario ml-auto text-sm" aria-live="polite" data-testid="conteo">
          {t.resultados.replace("{n}", String(lista.length))}
        </p>
      </div>

      {lista.length ? (
        <ul className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4" data-testid="grilla-catalogo">
          {lista.map((p, i) => (
            <li key={p.slug}>
              <TarjetaProducto p={p} lang={lang} prioridad={i < 4} nivel="h2" />
            </li>
          ))}
        </ul>
      ) : (
        <div className="py-24 text-center">
          <p className="t-h3">{t.vacio}</p>
          <button type="button" className="boton boton-borde mt-6" onClick={limpiar}>
            {t.limpiar}
          </button>
        </div>
      )}
    </div>
  );
}
