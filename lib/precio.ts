import type { Locale } from "./i18n";

const fmtEs = new Intl.NumberFormat("es-CO", { style: "currency", currency: "COP", maximumFractionDigits: 0 });
const fmtEn = new Intl.NumberFormat("en-US", { maximumFractionDigits: 0 });

/** ES: "$ 6.400.000" · EN: "COP 6,400,000" (sin depender de los datos ICU del entorno). */
export function formatoCOP(valor: number, lang: Locale): string {
  if (lang === "en") return `COP ${fmtEn.format(valor)}`;
  return fmtEs.format(valor).replace(/\s/g, " ");
}

/** Cuota mensual sin interés, redondeada a la centena. */
export const cuota = (valor: number, meses = 24) => Math.ceil(valor / meses / 100) * 100;
