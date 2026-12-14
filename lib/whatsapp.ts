/** Número de demostración; se puede cambiar con NEXT_PUBLIC_WHATSAPP. */
export const WHATSAPP = (process.env.NEXT_PUBLIC_WHATSAPP ?? "+57 300 000 0000").replace(/[^\d]/g, "");

export function enlaceWhatsApp(mensaje?: string): string {
  const base = `https://wa.me/${WHATSAPP}`;
  return mensaje ? `${base}?text=${encodeURIComponent(mensaje)}` : base;
}

export function plantilla(texto: string, datos: Record<string, string>): string {
  return texto.replace(/\{(\w+)\}/g, (_, k: string) => datos[k] ?? "");
}

export const WHATSAPP_VISIBLE = "+57 300 000 0000";
export const MAPA = "https://www.openstreetmap.org/search?query=Calle%2093%20%2313-24%20Bogot%C3%A1";
