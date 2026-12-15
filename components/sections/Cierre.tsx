import { getDict, type Locale } from "@/lib/i18n";
import { enlaceWhatsApp } from "@/lib/whatsapp";
import { Progreso } from "@/components/motion/Progreso";

/** Cierre: la palabra «cénit» y su punto naranja, que crece hasta llenar el fondo; luego el CTA de WhatsApp. */
export function Cierre({ lang }: { lang: Locale }) {
  const t = getDict(lang);
  return (
    <Progreso as="section" modo="pin" className="cierre oscuro" data-tema="oscuro" data-testid="cierre">
      <div className="cierre-pin">
        <div className="cierre-marca" aria-hidden="true">
          <span className="cierre-palabra">cénit</span>
          <span className="cierre-punto" />
        </div>
        <div className="cierre-texto contenedor">
          <h2 className="t-h1 max-w-[16ch]">{t.cierre.titulo}</h2>
          <p className="t-lead mt-5 max-w-[42ch] text-tinta/80">{t.cierre.texto}</p>
          <a
            href={enlaceWhatsApp(t.cierre.mensaje)}
            target="_blank"
            rel="noopener noreferrer"
            className="boton mt-8 bg-tinta text-hueso hover:bg-carbon"
            data-testid="cta-whatsapp-cierre"
          >
            <svg viewBox="0 0 24 24" className="size-5" aria-hidden="true">
              <path
                fill="currentColor"
                d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.3-.4.8-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.4.1-.6.3-.2.2-.8.8-.8 2s.8 2.3 1 2.5c.1.2 1.7 2.6 4.1 3.6 1.5.7 2.1.7 2.9.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.1-1.2l-.4-.3Z"
              />
            </svg>
            {t.cierre.cta}
          </a>
          <ul className="mt-12 grid max-w-xl grid-cols-2 gap-6 text-sm">
            {t.cierre.tiendas.map((s) => (
              <li key={s.ciudad} className="border-t border-tinta/20 pt-3">
                <span className="font-semibold">{s.ciudad}</span>
                <span className="mt-1 block text-tinta/85">{s.direccion}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </Progreso>
  );
}
