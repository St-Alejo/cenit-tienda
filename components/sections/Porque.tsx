import { getDict, type Locale } from "@/lib/i18n";
import { Titular } from "@/components/motion/Titular";

const ICONOS = [
  // escudo, cuotas, intercambio, entrega
  "M12 3 5 6v5c0 4.5 3 8 7 10 4-2 7-5.5 7-10V6l-7-3Zm-3 9 2 2 4-4",
  "M4 7h16v10H4zM4 10h16M8 14h3",
  "M7 7h10l-3-3M17 17H7l3 3M17 7v6M7 17v-6",
  "M3 7h11v8H3zM14 10h4l3 3v2h-7M7 18a2 2 0 1 0 0-.01M17 18a2 2 0 1 0 0-.01",
];

export function Porque({ lang }: { lang: Locale }) {
  const t = getDict(lang);
  return (
    <section className="bg-niebla py-24 md:py-32" data-tema="claro" data-testid="porque">
      <div className="contenedor">
        <p className="t-eyebrow text-cenit-hondo revela">{t.porque.eyebrow}</p>
        <Titular className="t-h2 mt-4 max-w-[20ch]" i={1}>
          {t.porque.titulo}
        </Titular>
        <ul className="mt-14 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {t.porque.items.map((it, i) => (
            <li
              key={it.titulo}
              className="revela group rounded-[1.75rem] bg-hueso p-7 transition-transform duration-700 ease-[var(--ease-cenit)] hover:-translate-y-1"
              style={{ ["--i" as string]: i + 2 }}
            >
              <svg viewBox="0 0 24 24" className="size-8 text-cenit-hondo" aria-hidden="true">
                <path d={ICONOS[i]} fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
              </svg>
              <h3 className="mt-10 text-lg font-semibold tracking-[-0.02em]">{it.titulo}</h3>
              <p className="secundario mt-2 text-[0.95rem] leading-relaxed">{it.texto}</p>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
