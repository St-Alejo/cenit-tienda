import { existsSync } from "node:fs";
import path from "node:path";
import { notFound } from "next/navigation";
import { isLocale } from "@/lib/i18n";
import { porSlug } from "@/lib/productos";
import { Hero } from "@/components/sections/Hero";
import { SeccionIphone } from "@/components/sections/SeccionIphone";
import { SeccionAirpods } from "@/components/sections/SeccionAirpods";
import { SeccionWatch } from "@/components/sections/SeccionWatch";
import { IpadMac } from "@/components/sections/IpadMac";
import { Porque } from "@/components/sections/Porque";
import { Destacados } from "@/components/sections/Destacados";
import { Cierre } from "@/components/sections/Cierre";

/** Colores del iPhone con secuencia renderizada (se detectan al compilar). */
function coloresIphone() {
  const ids = porSlug("iphone-17-pro")!.colores.map((c) => c.id);
  return ids.filter((id) => existsSync(path.join(process.cwd(), "public", "seq", `iphone-${id}`, "manifest.json")));
}

export default async function Inicio({ params }: PageProps<"/[lang]">) {
  const { lang } = await params;
  if (!isLocale(lang)) notFound();
  return (
    <>
      <Hero lang={lang} />
      <SeccionIphone lang={lang} colores={coloresIphone()} />
      <SeccionAirpods lang={lang} />
      <SeccionWatch lang={lang} />
      <IpadMac lang={lang} />
      <Porque lang={lang} />
      <Destacados lang={lang} />
      <Cierre lang={lang} />
    </>
  );
}
