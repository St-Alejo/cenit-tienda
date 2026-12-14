import Link from "next/link";
import { getDict, ruta, type Locale } from "@/lib/i18n";
import { categorias } from "@/lib/productos";
import { WHATSAPP_VISIBLE, enlaceWhatsApp } from "@/lib/whatsapp";
import { Logo } from "@/components/ui/Logo";

export function Footer({ lang }: { lang: Locale }) {
  const t = getDict(lang);
  return (
    <footer className="oscuro border-t border-white/10" data-tema="oscuro">
      <div className="contenedor grid gap-12 py-16 md:grid-cols-[1.4fr_1fr_1fr_1.2fr]">
        <div>
          <Logo className="text-4xl" />
          <p className="secundario mt-4 max-w-[26ch]">{t.footer.lema}</p>
        </div>
        <div>
          <h2 className="t-eyebrow secundario">{t.footer.columnas.tienda}</h2>
          <ul className="mt-4 space-y-2 text-sm">
            {categorias.map((c) => (
              <li key={c}>
                <Link href={`${ruta(lang, "catalogo")}?c=${c}`} className="enlace">
                  {t.tienda.categorias[c]}
                </Link>
              </li>
            ))}
          </ul>
        </div>
        <div>
          <h2 className="t-eyebrow secundario">{t.footer.columnas.ayuda}</h2>
          <ul className="mt-4 space-y-2 text-sm">
            {t.footer.ayuda.map((a) => (
              <li key={a}>
                <a href={enlaceWhatsApp(`${t.cierre.mensaje} (${a})`)} target="_blank" rel="noopener noreferrer" className="enlace">
                  {a}
                </a>
              </li>
            ))}
          </ul>
        </div>
        <div>
          <h2 className="t-eyebrow secundario">{t.footer.columnas.visita}</h2>
          <ul className="mt-4 space-y-3 text-sm">
            {t.cierre.tiendas.map((s) => (
              <li key={s.ciudad}>
                <span className="font-medium">{s.ciudad}</span>
                <br />
                <span className="secundario">{s.direccion}</span>
              </li>
            ))}
            <li>
              <a href={enlaceWhatsApp(t.cierre.mensaje)} target="_blank" rel="noopener noreferrer" className="enlace font-mono">
                {WHATSAPP_VISIBLE}
              </a>
            </li>
          </ul>
        </div>
      </div>
      <div className="contenedor flex flex-col gap-3 border-t border-white/10 py-6 text-xs text-ceniza md:flex-row md:justify-between">
        <p className="max-w-[80ch]">{t.footer.legal}</p>
        <p className="shrink-0">
          {t.footer.derechos} · {t.footer.hecho}
        </p>
      </div>
    </footer>
  );
}
