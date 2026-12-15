import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { getDict, isLocale, ruta } from "@/lib/i18n";
import { Catalogo } from "@/components/tienda/Catalogo";
import { Titular } from "@/components/motion/Titular";

export async function generateMetadata({ params }: PageProps<"/[lang]/catalogo">): Promise<Metadata> {
  const { lang } = await params;
  if (!isLocale(lang)) return {};
  const t = getDict(lang);
  return {
    title: t.meta.catalogo,
    description: t.tienda.texto,
    alternates: { canonical: ruta(lang, "catalogo"), languages: { es: ruta("es", "catalogo"), en: ruta("en", "catalogo") } },
  };
}

export default async function PaginaCatalogo({ params }: PageProps<"/[lang]/catalogo">) {
  const { lang } = await params;
  if (!isLocale(lang)) notFound();
  const t = getDict(lang).tienda;
  return (
    <div className="min-h-svh bg-niebla" data-tema="claro">
      <header className="contenedor pb-10 pt-32 md:pt-40">
        <Titular as="h1" className="t-display">{t.titulo}</Titular>
        <p className="t-lead secundario mt-5 max-w-[48ch] revela" style={{ ["--i" as string]: 1 }}>
          {t.texto}
        </p>
      </header>
      <Catalogo lang={lang} />
    </div>
  );
}
