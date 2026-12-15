import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { getDict, isLocale, locales, ruta } from "@/lib/i18n";
import { porSlug, productos } from "@/lib/productos";
import { DetalleProducto } from "@/components/tienda/DetalleProducto";
import { TarjetaProducto } from "@/components/tienda/TarjetaProducto";

export const dynamicParams = false;
export function generateStaticParams() {
  return locales.flatMap((lang) => productos.map((p) => ({ lang, slug: p.slug })));
}

export async function generateMetadata({ params }: PageProps<"/[lang]/producto/[slug]">): Promise<Metadata> {
  const { lang, slug } = await params;
  const p = porSlug(slug);
  if (!isLocale(lang) || !p) return {};
  return {
    title: `${p.nombre} · Cénit`,
    description: p.descripcion[lang],
    openGraph: { images: [p.img] },
    alternates: { canonical: ruta(lang, "producto", slug), languages: { es: ruta("es", "producto", slug), en: ruta("en", "producto", slug) } },
  };
}

export default async function PaginaProducto({ params }: PageProps<"/[lang]/producto/[slug]">) {
  const { lang, slug } = await params;
  const p = porSlug(slug);
  if (!isLocale(lang) || !p) notFound();
  const t = getDict(lang);
  const relacionados = productos.filter((x) => x.slug !== p.slug && x.categoria === p.categoria).concat(productos.filter((x) => x.destacado && x.categoria !== p.categoria)).slice(0, 4);
  return (
    <div className="bg-hueso" data-tema="claro">
      <DetalleProducto p={p} lang={lang} />
      <section className="bg-niebla py-20">
        <div className="contenedor">
          <h2 className="t-h2">{t.producto.relacionados}</h2>
          <ul className="sin-barra -mx-5 mt-8 flex snap-x snap-mandatory gap-4 overflow-x-auto scroll-px-5 px-5 pb-4 sm:mx-0 sm:grid sm:grid-cols-2 sm:overflow-visible sm:px-0 lg:grid-cols-4" data-testid="relacionados">
            {relacionados.map((r) => (
              <li key={r.slug} className="w-[72vw] max-w-[18rem] shrink-0 snap-start sm:w-auto sm:max-w-none">
                <TarjetaProducto p={r} lang={lang} />
              </li>
            ))}
          </ul>
        </div>
      </section>
    </div>
  );
}
