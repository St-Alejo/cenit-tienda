import type { Metadata, Viewport } from "next";
import { notFound } from "next/navigation";
import { Geist, Geist_Mono } from "next/font/google";
import { SITE_URL, getDict, isLocale, locales } from "@/lib/i18n";
import { Navbar } from "@/components/layout/Navbar";
import { Footer } from "@/components/layout/Footer";
import { Movimiento } from "@/components/motion/Movimiento";
import "../globals.css";

const geist = Geist({ subsets: ["latin"], variable: "--font-geist", display: "swap" });
const geistMono = Geist_Mono({ subsets: ["latin"], variable: "--font-geist-mono", display: "swap", weight: ["400", "500"] });

export const dynamicParams = false;
export function generateStaticParams() {
  return locales.map((lang) => ({ lang }));
}

export const viewport: Viewport = {
  themeColor: "#0A0A0B",
  width: "device-width",
  initialScale: 1,
};

export async function generateMetadata({ params }: LayoutProps<"/[lang]">): Promise<Metadata> {
  const { lang } = await params;
  if (!isLocale(lang)) return {};
  const t = getDict(lang);
  return {
    metadataBase: new URL(SITE_URL),
    title: { default: t.meta.sitio, template: "%s" },
    description: t.meta.descripcion,
    applicationName: "Cénit",
    formatDetection: { telephone: false },
    openGraph: { siteName: "Cénit", locale: lang === "es" ? "es_CO" : "en_US", type: "website", images: ["/og.jpg"] },
    alternates: { languages: { es: "/es", en: "/en" } },
  };
}

// Antes del primer pintado: marca JS y movimiento para que el CSS prepare pins y reveals.
const scriptCabecera = `(function(){var d=document.documentElement;d.classList.add('js');try{if(!matchMedia('(prefers-reduced-motion: reduce)').matches&&!/[?&]estatico=1/.test(location.search)){d.classList.add('mov')}}catch(e){}})();`;

export default async function LayoutIdioma({ children, params }: LayoutProps<"/[lang]">) {
  const { lang } = await params;
  if (!isLocale(lang)) notFound();
  const t = getDict(lang);
  return (
    <html lang={lang} className={`${geist.variable} ${geistMono.variable}`} suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: scriptCabecera }} />
      </head>
      <body>
        <a href="#contenido" className="sr-only-focusable fixed left-3 top-3 z-[100] rounded-full bg-tinta px-5 py-3 text-hueso">
          {t.nav.saltar}
        </a>
        <Navbar lang={lang} />
        <main id="contenido" tabIndex={-1} className="outline-none">
          {children}
        </main>
        <Footer lang={lang} />
        <Movimiento />
      </body>
    </html>
  );
}
