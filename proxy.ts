import { NextResponse, type NextRequest } from "next/server";

/** "/" redirige al idioma preferido del navegador (es por defecto). */
export function proxy(req: NextRequest) {
  const al = (req.headers.get("accept-language") ?? "").toLowerCase();
  const prefs = al
    .split(",")
    .map((p) => {
      const [tag, q] = p.trim().split(";q=");
      return { tag: tag.slice(0, 2), q: q ? Number(q) : 1 };
    })
    .filter((p) => p.tag === "es" || p.tag === "en")
    .sort((a, b) => b.q - a.q);
  const lang = prefs[0]?.tag ?? "es";
  const url = req.nextUrl.clone();
  url.pathname = `/${lang}`;
  return NextResponse.redirect(url, 307);
}

export const config = { matcher: ["/"] };
