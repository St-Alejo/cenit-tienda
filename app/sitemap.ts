import type { MetadataRoute } from "next";
import { SITE_URL, locales, ruta } from "@/lib/i18n";
import { productos } from "@/lib/productos";

export default function sitemap(): MetadataRoute.Sitemap {
  return locales.flatMap((l) => [
    { url: `${SITE_URL}${ruta(l, "inicio")}`, priority: 1 },
    { url: `${SITE_URL}${ruta(l, "catalogo")}`, priority: 0.8 },
    ...productos.map((p) => ({ url: `${SITE_URL}${ruta(l, "producto", p.slug)}`, priority: 0.6 })),
  ]);
}
