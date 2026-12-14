import Link from "next/link";
import { getDict, ruta, type Locale } from "@/lib/i18n";
import { formatoCOP } from "@/lib/precio";
import { porSlug, precioDesde } from "@/lib/productos";
import { enlaceWhatsApp } from "@/lib/whatsapp";
import { Progreso } from "@/components/motion/Progreso";

export function Hero({ lang }: { lang: Locale }) {
  const t = getDict(lang);
  const pro = porSlug("iphone-17-pro")!;
  return (
    <Progreso as="section" modo="pin" className="hero oscuro relative" data-tema="oscuro" data-testid="hero">
      <div className="hero-escena">
        <div className="hero-halo" aria-hidden="true" />
        <picture>
          <source media="(max-width: 767px), (orientation: portrait)" srcSet="/img/hero-p.webp" />
          <img src="/img/hero.webp" alt={t.hero.alt} className="hero-img" fetchPriority="high" decoding="async" />
        </picture>
        <div className="contenedor hero-texto">
          <p className="t-eyebrow text-ceniza revela" style={{ ["--i" as string]: 0 }}>
            {t.hero.eyebrow}
          </p>
          <h1 className="t-display mt-5">
            {t.hero.titulo.map((l, i) => (
              <span key={l} className="linea">
                <span className={`revela inline-block ${i === 1 ? "text-cenit" : ""}`} style={{ ["--i" as string]: i + 1 }}>
                  {l}
                </span>
              </span>
            ))}
          </h1>
          <p className="t-lead secundario mt-6 max-w-[38ch] revela" style={{ ["--i" as string]: 3 }}>
            {t.hero.texto}
          </p>
          <div className="mt-8 flex flex-wrap gap-3 revela" style={{ ["--i" as string]: 4 }}>
            <Link href={ruta(lang, "catalogo")} className="boton boton-primario" data-testid="cta-catalogo">
              {t.hero.ctaCatalogo}
            </Link>
            <a href={enlaceWhatsApp(t.cierre.mensaje)} target="_blank" rel="noopener noreferrer" className="boton boton-borde">
              {t.hero.ctaWhatsapp}
            </a>
          </div>
          <p className="mt-8 font-mono text-xs text-ceniza revela" style={{ ["--i" as string]: 5 }}>
            {t.hero.desde} <span className="text-hueso">{formatoCOP(precioDesde(pro), lang)}</span>
          </p>
        </div>
        <span className="hero-scroll t-eyebrow text-ceniza" aria-hidden="true">
          {t.hero.scroll}
        </span>
      </div>
    </Progreso>
  );
}
