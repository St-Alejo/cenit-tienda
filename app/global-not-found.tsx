import type { Metadata } from "next";
import Link from "next/link";
import { Geist } from "next/font/google";
import { Logo } from "@/components/ui/Logo";
import "./globals.css";

const geist = Geist({ subsets: ["latin"], variable: "--font-geist" });

export const metadata: Metadata = {
  title: "Página no encontrada · Cénit",
  robots: { index: false },
};

export default function GlobalNotFound() {
  return (
    <html lang="es" className={geist.variable}>
      <body className="oscuro">
        <main className="contenedor flex min-h-svh flex-col items-start justify-center gap-6" data-testid="pagina-404">
          <Logo className="text-5xl" />
          <h1 className="t-h1">Esta página no existe.</h1>
          <p className="secundario">
            Quizá el enlace cambió. <span lang="en">This page doesn’t exist.</span>
          </p>
          <div className="flex flex-wrap gap-3">
            <Link href="/es" className="boton boton-primario">
              Volver al inicio
            </Link>
            <Link href="/en" lang="en" className="boton boton-borde">
              Back home
            </Link>
          </div>
        </main>
      </body>
    </html>
  );
}
