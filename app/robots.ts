import type { MetadataRoute } from "next";
import { SITE_URL } from "@/lib/i18n";

export default function robots(): MetadataRoute.Robots {
  return { rules: [{ userAgent: "*", allow: "/", disallow: ["/es/carrito", "/en/cart"] }], sitemap: `${SITE_URL}/sitemap.xml` };
}
