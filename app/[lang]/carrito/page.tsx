import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { getDict, isLocale } from "@/lib/i18n";
import { Carrito } from "@/components/tienda/Carrito";

export async function generateMetadata({ params }: PageProps<"/[lang]/carrito">): Promise<Metadata> {
  const { lang } = await params;
  if (!isLocale(lang)) return {};
  return { title: getDict(lang).meta.carrito, robots: { index: false } };
}

export default async function PaginaCarrito({ params }: PageProps<"/[lang]/carrito">) {
  const { lang } = await params;
  if (!isLocale(lang)) notFound();
  const t = getDict(lang).carrito;
  return (
    <div className="min-h-svh bg-hueso" data-tema="claro">
      <div className="contenedor pt-32 md:pt-40">
        <h1 className="t-h1">{t.titulo}</h1>
        <div className="mt-10">
          <Carrito lang={lang} />
        </div>
      </div>
    </div>
  );
}
