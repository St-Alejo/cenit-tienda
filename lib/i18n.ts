import { es } from "@/messages/es";
import { en } from "@/messages/en";

export const locales = ["es", "en"] as const;
export type Locale = (typeof locales)[number];
export const defaultLocale: Locale = "es";

export const isLocale = (v: string): v is Locale => (locales as readonly string[]).includes(v);

export type Dict = typeof es;
const dicts: Record<Locale, Dict> = { es, en };
export const getDict = (l: Locale): Dict => dicts[l];

/** Segmentos de ruta por idioma. Las carpetas físicas usan el segmento en español. */
export const rutas = {
  inicio: { es: "", en: "" },
  catalogo: { es: "catalogo", en: "catalog" },
  producto: { es: "producto", en: "product" },
  carrito: { es: "carrito", en: "cart" },
} as const;
export type RutaKey = keyof typeof rutas;

export function ruta(lang: Locale, key: RutaKey, slug?: string): string {
  const seg = rutas[key][lang];
  return `/${lang}${seg ? `/${seg}` : ""}${slug ? `/${slug}` : ""}`;
}

/** Devuelve la ruta equivalente en el otro idioma (conserva slug, query y hash). */
export function traducirRuta(pathname: string, to: Locale): string {
  const [path, ...resto] = pathname.split(/(?=[?#])/);
  const partes = path.split("/").filter(Boolean);
  const from = partes[0] && isLocale(partes[0]) ? partes[0] : defaultLocale;
  const seg = partes[1];
  const slug = partes[2];
  let key: RutaKey = "inicio";
  if (seg) {
    const hallada = (Object.keys(rutas) as RutaKey[]).find((k) => rutas[k][from] === seg || rutas[k].es === seg);
    if (hallada) key = hallada;
  }
  return ruta(to, key, slug) + resto.join("");
}

export const otroIdioma = (l: Locale): Locale => (l === "es" ? "en" : "es");

/** URL pública; tolera espacios, BOM o saltos de línea en la variable y cae al dominio por defecto. */
export const SITE_URL = (() => {
  const crudo = (process.env.NEXT_PUBLIC_SITE_URL ?? "").replace(/[^\x21-\x7e]/g, "").replace(/\/$/, "");
  try {
    return new URL(crudo).origin;
  } catch {
    return "https://cenit-tienda.vercel.app";
  }
})();
