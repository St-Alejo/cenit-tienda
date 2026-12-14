import Link from "next/link";
import { getDict, ruta, type Locale } from "@/lib/i18n";
import { ScrollSecuencia } from "@/components/motion/ScrollSecuencia";

/** AirPods Pro 3: el estuche se abre y los auriculares salen girando. Fondo claro. */
export function SeccionAirpods({ lang }: { lang: Locale }) {
  const t = getDict(lang);
  return (
    <ScrollSecuencia
      id="airpods"
      testId="seq-airpods"
      base="/seq/airpods"
      recorrido={360}
      tema="claro"
      fondo="#F6F5F2"
      alt={t.airpods.poster}
      ajusteP="ancho"
      alineaP={0.3}
    >
      <div className="seq-capa">
        <header className="contenedor airpods-cabeza paso" data-rango="0,0.5" data-sale="">
          <p className="t-eyebrow text-cenit-hondo">{t.airpods.eyebrow}</p>
          <h2 className="t-display mt-4 max-w-[12ch]">{t.airpods.titulo}</h2>
        </header>
        <div className="contenedor airpods-pie paso" data-rango="0.5,1">
          <p className="t-lead max-w-[40ch] text-tinta/80">{t.airpods.texto}</p>
          <dl className="mt-8 grid max-w-3xl grid-cols-1 gap-6 sm:grid-cols-3">
            {t.airpods.datos.map((d) => (
              <div key={d.valor} className="border-t border-tinta/15 pt-4">
                <dt className="text-4xl font-semibold tracking-[-0.045em]">{d.valor}</dt>
                <dd className="secundario mt-2 text-sm">{d.texto}</dd>
              </div>
            ))}
          </dl>
          <Link href={ruta(lang, "producto", "airpods-pro-3")} className="boton boton-primario mt-8">
            {t.airpods.cta}
          </Link>
        </div>
      </div>
    </ScrollSecuencia>
  );
}
