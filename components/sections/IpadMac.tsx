import Link from "next/link";
import { getDict, ruta, type Locale } from "@/lib/i18n";
import { Progreso } from "@/components/motion/Progreso";
import { Titular } from "@/components/motion/Titular";

/** iPad y Mac: dos escenas de estilo de vida con escala al fijarse y parallax de capas. */
export function IpadMac({ lang }: { lang: Locale }) {
  const t = getDict(lang);
  const escenas = [
    { clave: "mac", d: t.ipadMac.mac, img: "/img/escena-mac", slug: "macbook-air-13" },
    { clave: "ipad", d: t.ipadMac.ipad, img: "/img/escena-ipad", slug: "ipad-air" },
  ];
  return (
    <section id="ipad-mac" data-tema="claro" className="bg-hueso py-24 md:py-36" data-testid="ipad-mac">
      <header className="contenedor">
        <p className="t-eyebrow text-cenit-hondo revela">{t.ipadMac.eyebrow}</p>
        <Titular className="t-h1 mt-4 max-w-[16ch]" i={1}>
          {t.ipadMac.titulo}
        </Titular>
      </header>
      <div className="mt-14 flex flex-col gap-6 md:mt-20">
        {escenas.map((e) => (
          <Progreso key={e.clave} modo="pin" className="escena" data-escena={e.clave}>
            <div className="escena-pin">
              <div className="escena-marco">
                <picture>
                  <source media="(max-width: 767px)" srcSet={`${e.img}-p.webp`} />
                  <img src={`${e.img}.webp`} alt={e.d.alt} className="escena-img" loading="lazy" decoding="async" />
                </picture>
                <div className="escena-velo" aria-hidden="true" />
                <div className="escena-texto">
                  <h3 className="t-h2">{e.d.titulo}</h3>
                  <p className="mt-3 max-w-[30ch] text-hueso/85">{e.d.texto}</p>
                  <Link href={ruta(lang, "producto", e.slug)} className="boton mt-6 bg-hueso text-tinta hover:bg-white">
                    {lang === "es" ? `Ver ${e.d.titulo}` : `See ${e.d.titulo}`}
                  </Link>
                </div>
              </div>
            </div>
          </Progreso>
        ))}
      </div>
    </section>
  );
}
