import type { NextConfig } from "next";

// Rutas en inglés: las carpetas físicas usan el segmento en español y se reescriben.
const enRewrites: Array<[string, string]> = [
  ["catalog", "catalogo"],
  ["product", "producto"],
  ["cart", "carrito"],
];

const nextConfig: NextConfig = {
  reactStrictMode: true,
  poweredByHeader: false,
  experimental: {
    globalNotFound: true,
  },
  turbopack: {
    root: process.cwd(),
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
  async rewrites() {
    return enRewrites.flatMap(([en, es]) => [
      { source: `/en/${en}`, destination: `/en/${es}` },
      { source: `/en/${en}/:slug`, destination: `/en/${es}/:slug` },
    ]);
  },
  async redirects() {
    return enRewrites.flatMap(([en, es]) => [
      { source: `/en/${es}`, destination: `/en/${en}`, permanent: true },
      { source: `/en/${es}/:slug`, destination: `/en/${en}/:slug`, permanent: true },
    ]);
  },
  async headers() {
    return [
      { source: "/seq/:path*", headers: [{ key: "Cache-Control", value: "public, max-age=31536000, immutable" }] },
      { source: "/img/:path*", headers: [{ key: "Cache-Control", value: "public, max-age=2592000, stale-while-revalidate=86400" }] },
    ];
  },
};

export default nextConfig;
