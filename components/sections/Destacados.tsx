import Link from "next/link";
import { getDict, ruta, type Locale } from "@/lib/i18n";
import { productos } from "@/lib/productos";
import { TarjetaProducto } from "@/components/tienda/TarjetaProducto";
import { Titular } from "@/components/motion/Titular";

export function Destacados({ lang }: { lang: Locale }) {
  const t = getDict(lang);
  const lista = productos.filter((p) => p.destacado);
  return (
    <section className="bg-niebla pb-24 md:pb-32" data-tema="claro" data-testid="destacados">
      <div className="contenedor flex flex-wrap items-end justify-between gap-6">
        <div>
          <p className="t-eyebrow text-cenit-hondo revela">{t.destacados.eyebrow}</p>
          <Titular className="t-h2 mt-4" i={1}>
            {t.destacados.titulo}
          </Titular>
        </div>
        <Link href={ruta(lang, "catalogo")} className="enlace text-sm font-medium text-cenit-hondo">
          {t.destacados.verTodo} →
        </Link>
      </div>
      <ul className="sin-barra contenedor mt-10 flex snap-x snap-mandatory gap-4 overflow-x-auto pb-4" data-testid="carrusel-destacados">
        {lista.map((p) => (
          <li key={p.slug} className="w-[78vw] max-w-[20rem] shrink-0 snap-start sm:w-[19rem]">
            <TarjetaProducto p={p} lang={lang} />
          </li>
        ))}
      </ul>
    </section>
  );
}
