"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { getDict, otroIdioma, ruta, traducirRuta, type Locale } from "@/lib/i18n";
import { useCarrito } from "@/lib/carrito";
import { enlaceWhatsApp } from "@/lib/whatsapp";
import { Logo } from "@/components/ui/Logo";

/**
 * Barra fija translúcida. Toma el tema (claro/oscuro) de la sección que tiene debajo
 * (`data-tema` en cada sección), así el contraste se mantiene sobre negro y sobre hueso.
 */
export function Navbar({ lang }: { lang: Locale }) {
  const t = getDict(lang);
  const path = usePathname() ?? `/${lang}`;
  const lineas = useCarrito();
  const unidades = lineas.reduce((n, l) => n + l.cantidad, 0);
  const [abierto, setAbierto] = useState(false);
  const [tema, setTema] = useState<"claro" | "oscuro">("oscuro");
  const ref = useRef<HTMLElement>(null);

  useEffect(() => {
    let raf = 0;
    const medir = () => {
      raf = 0;
      const y = (ref.current?.offsetHeight ?? 56) / 2;
      const secciones = document.querySelectorAll<HTMLElement>("[data-tema]");
      let actual: "claro" | "oscuro" = "claro";
      for (const s of secciones) {
        const r = s.getBoundingClientRect();
        if (r.top <= y && r.bottom > y) actual = s.dataset.tema === "oscuro" ? "oscuro" : "claro";
      }
      setTema(actual);
    };
    const pedir = () => {
      if (!raf) raf = requestAnimationFrame(medir);
    };
    medir();
    addEventListener("scroll", pedir, { passive: true });
    addEventListener("resize", pedir);
    return () => {
      removeEventListener("scroll", pedir);
      removeEventListener("resize", pedir);
      cancelAnimationFrame(raf);
    };
  }, [path]);

  // Al cambiar de ruta el menú se cierra (ajuste durante el render, sin efecto en cascada).
  const [pathPrevio, setPathPrevio] = useState(path);
  if (pathPrevio !== path) {
    setPathPrevio(path);
    setAbierto(false);
  }
  useEffect(() => {
    document.documentElement.style.overflow = abierto ? "hidden" : "";
    if (!abierto) return;
    const esc = (e: KeyboardEvent) => e.key === "Escape" && setAbierto(false);
    addEventListener("keydown", esc);
    return () => removeEventListener("keydown", esc);
  }, [abierto]);

  const inicio = ruta(lang, "inicio");
  const catalogo = ruta(lang, "catalogo");
  const enlaces = [
    { href: catalogo, texto: t.nav.catalogo },
    { href: `${inicio}#iphone`, texto: t.nav.iphone },
    { href: `${inicio}#airpods`, texto: t.nav.airpods },
    { href: `${inicio}#watch`, texto: t.nav.watch },
    { href: `${inicio}#ipad-mac`, texto: t.nav.ipadMac },
  ];
  const oscuro = tema === "oscuro" || abierto;

  return (
    <header
      ref={ref}
      data-testid="navbar"
      data-tema-nav={oscuro ? "oscuro" : "claro"}
      className={`fixed inset-x-0 top-0 z-50 transition-colors duration-500 ${
        oscuro ? "bg-tinta/70 text-hueso" : "bg-hueso/75 text-tinta"
      } backdrop-blur-xl backdrop-saturate-150`}
    >
      <nav className="contenedor flex h-14 items-center gap-6" aria-label="Principal">
        <Link href={inicio} className="mr-auto text-[1.45rem] leading-none" aria-label="Cénit, inicio">
          <Logo />
        </Link>
        <ul className="hidden items-center gap-7 text-[0.84rem] lg:flex">
          {enlaces.map((e) => (
            <li key={e.href}>
              <Link
                href={e.href}
                className={`enlace transition-opacity hover:opacity-100 ${e.href === catalogo ? "font-medium" : "opacity-80"}`}
                data-testid={e.href === catalogo ? "nav-catalogo" : undefined}
              >
                {e.texto}
              </Link>
            </li>
          ))}
        </ul>
        {/* En móvil y tableta el catálogo queda a la vista, sin abrir el menú. */}
        <Link
          href={catalogo}
          className="rounded-full border border-current/25 px-3 py-1 text-[0.8rem] font-medium lg:hidden"
          data-testid="nav-catalogo-movil"
        >
          {t.nav.catalogo}
        </Link>
        {/* Navegación completa: el <html> cambia de idioma y el script de cabecera debe volver a correr. */}
        <a
          href={traducirRuta(path, otroIdioma(lang))}
          hrefLang={otroIdioma(lang)}
          lang={otroIdioma(lang)}
          className="hidden font-mono text-xs tracking-wider opacity-85 hover:opacity-100 sm:block"
          aria-label={t.nav.idioma}
          data-testid="cambio-idioma"
        >
          {t.nav.idiomaCorto}
        </a>
        <Link href={ruta(lang, "carrito")} className="relative flex items-center gap-2 text-[0.84rem]" data-testid="enlace-carrito">
          <svg viewBox="0 0 24 24" className="size-5" aria-hidden="true">
            <path d="M5 8h14l-1.2 11.2a1 1 0 0 1-1 .8H7.2a1 1 0 0 1-1-.8L5 8Zm3 0V7a4 4 0 0 1 8 0v1" fill="none" stroke="currentColor" strokeWidth="1.6" />
          </svg>
          <span className="sr-only">{t.nav.carrito}</span>
          {unidades > 0 && (
            <span key={unidades} className="contador-salta absolute -right-2 -top-1.5 grid size-4 place-items-center rounded-full bg-cenit font-mono text-[0.62rem] font-medium text-tinta" data-testid="contador-carrito">
              {unidades}
            </span>
          )}
        </Link>
        <a
          href={enlaceWhatsApp(t.cierre.mensaje)}
          target="_blank"
          rel="noopener noreferrer"
          className="hidden rounded-full bg-whatsapp px-4 py-1.5 text-[0.8rem] font-medium text-white transition-colors hover:bg-[#0b6635] md:block"
        >
          {t.nav.whatsapp}
        </a>
        <button
          type="button"
          className="-mr-2 grid size-10 place-items-center lg:hidden"
          aria-expanded={abierto}
          aria-controls="menu-movil"
          aria-label={abierto ? t.nav.cerrar : t.nav.menu}
          onClick={() => setAbierto((v) => !v)}
          data-testid="boton-menu"
        >
          <span className="relative block h-3 w-5">
            <span className={`absolute left-0 block h-[1.5px] w-5 bg-current transition-transform duration-500 ${abierto ? "top-[5px] rotate-45" : "top-0"}`} />
            <span className={`absolute left-0 block h-[1.5px] w-5 bg-current transition-transform duration-500 ${abierto ? "top-[5px] -rotate-45" : "top-[10px]"}`} />
          </span>
        </button>
      </nav>
      <div
        id="menu-movil"
        hidden={!abierto}
        className="h-[calc(100svh-3.5rem)] overflow-y-auto bg-tinta px-6 pb-10 pt-6 text-hueso lg:hidden"
        data-testid="menu-movil"
      >
        <ul className="flex flex-col gap-1">
          {enlaces.map((e, i) => (
            <li key={e.href} style={{ animationDelay: `${i * 50}ms` }} className="menu-item">
              <Link href={e.href} onClick={() => setAbierto(false)} className="block py-2 text-3xl font-semibold tracking-[-0.035em]">
                {e.texto}
              </Link>
            </li>
          ))}
        </ul>
        <div className="mt-10 flex flex-col gap-3">
          <a href={enlaceWhatsApp(t.cierre.mensaje)} target="_blank" rel="noopener noreferrer" className="boton boton-whatsapp">
            {t.hero.ctaWhatsapp}
          </a>
          <a href={traducirRuta(path, otroIdioma(lang))} hrefLang={otroIdioma(lang)} lang={otroIdioma(lang)} className="boton boton-borde">
            {t.nav.idioma}
          </a>
        </div>
      </div>
    </header>
  );
}
