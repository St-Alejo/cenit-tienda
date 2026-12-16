/** Catálogo de Cénit. Precios ficticios en COP (IVA incluido), diciembre de 2026. */

export type Categoria = "iphone" | "airpods" | "watch" | "ipad" | "mac";
export const categorias: Categoria[] = ["iphone", "airpods", "watch", "ipad", "mac"];

export interface Color {
  id: string;
  hex: string;
  nombre: { es: string; en: string };
  /** Imagen del producto en ese color (si no hay, se usa la principal). */
  img?: string;
}

export interface Opcion {
  id: string;
  etiqueta: string;
  /** Capacidad en GB (para el filtro); 0 si no aplica. */
  gb: number;
  precio: number;
}

export interface Producto {
  slug: string;
  categoria: Categoria;
  nombre: string;
  lema: { es: string; en: string };
  descripcion: { es: string; en: string };
  img: string;
  galeria: string[];
  colores: Color[];
  opciones: Opcion[];
  specs: { es: [string, string][]; en: [string, string][] };
  nuevo?: boolean;
  destacado?: boolean;
}

const c = (id: string, hex: string, es: string, en: string, img?: string): Color => ({ id, hex, nombre: { es, en }, img });
const gb = (g: number, precio: number): Opcion => ({ id: `${g}`, etiqueta: g >= 1024 ? `${g / 1024} TB` : `${g} GB`, gb: g, precio });

export const productos: Producto[] = [
  {
    slug: "iphone-17-pro",
    categoria: "iphone",
    nombre: "iPhone 17 Pro",
    lema: { es: "Aluminio forjado. Tres cámaras de 48 MP.", en: "Forged aluminium. Three 48 MP cameras." },
    descripcion: {
      es: "El Pro más resistente hasta ahora, con meseta de cámaras de lado a lado, zoom óptico de 8x y batería para todo el día. Lo entregamos activado y con tus datos pasados si lo pides.",
      en: "The toughest Pro yet, with an edge-to-edge camera plateau, 8x optical zoom and all-day battery. We hand it over activated, with your data moved across if you ask.",
    },
    img: "/img/productos/iphone-17-pro-naranja-v7.webp",
    galeria: ["/img/productos/iphone-17-pro-naranja-v7.webp", "/img/productos/iphone-17-pro-azul-v7.webp", "/img/productos/iphone-17-pro-plata-v7.webp"],
    colores: [
      c("naranja", "#C8511F", "Naranja cósmico", "Cosmic orange", "/img/productos/iphone-17-pro-naranja-v7.webp"),
      c("azul", "#1E2A44", "Azul profundo", "Deep blue", "/img/productos/iphone-17-pro-azul-v7.webp"),
      c("plata", "#D9D8D5", "Plata", "Silver", "/img/productos/iphone-17-pro-plata-v7.webp"),
    ],
    opciones: [gb(256, 6299000), gb(512, 7399000), gb(1024, 8799000)],
    specs: {
      es: [["Pantalla", "6,3 in Super Retina XDR, 120 Hz"], ["Chip", "A19 Pro"], ["Cámaras", "48 MP principal, ultra gran angular y teleobjetivo 8x"], ["Batería", "Hasta 31 h de video"], ["Conector", "USB‑C 3, 10 Gb/s"]],
      en: [["Display", "6.3 in Super Retina XDR, 120 Hz"], ["Chip", "A19 Pro"], ["Cameras", "48 MP main, ultra wide and 8x telephoto"], ["Battery", "Up to 31 h video"], ["Port", "USB‑C 3, 10 Gb/s"]],
    },
    nuevo: true,
    destacado: true,
  },
  {
    slug: "iphone-17",
    categoria: "iphone",
    nombre: "iPhone 17",
    lema: { es: "Pantalla de 120 Hz, ahora en el modelo de todos.", en: "120 Hz display, now on everyone's iPhone." },
    descripcion: {
      es: "Pantalla ProMotion de 6,3 in, cámara frontal cuadrada que encuadra en horizontal sin girar el teléfono y el doble de almacenamiento base.",
      en: "6.3 in ProMotion display, a square front camera that frames landscape without turning the phone, and double the base storage.",
    },
    img: "/img/productos/iphone-17-v7.webp",
    galeria: ["/img/productos/iphone-17-v7.webp"],
    colores: [c("lavanda", "#C9B9DD", "Lavanda", "Lavender"), c("salvia", "#A9B79A", "Salvia", "Sage"), c("negro", "#222225", "Negro", "Black"), c("blanco", "#F2F1EE", "Blanco", "White")],
    opciones: [gb(256, 4499000), gb(512, 5499000)],
    specs: {
      es: [["Pantalla", "6,3 in, 120 Hz"], ["Chip", "A19"], ["Cámaras", "Fusión 48 MP + ultra gran angular 48 MP"], ["Batería", "Hasta 30 h de video"]],
      en: [["Display", "6.3 in, 120 Hz"], ["Chip", "A19"], ["Cameras", "48 MP Fusion + 48 MP ultra wide"], ["Battery", "Up to 30 h video"]],
    },
    destacado: true,
  },
  {
    slug: "iphone-air",
    categoria: "iphone",
    nombre: "iPhone Air",
    lema: { es: "5,6 mm. Lo vas a querer tocar.", en: "5.6 mm. You'll want to hold it." },
    descripcion: {
      es: "El iPhone más delgado que se ha hecho, en titanio, con pantalla de 6,5 in y una sola cámara de 48 MP que hace el trabajo de dos.",
      en: "The thinnest iPhone ever made, in titanium, with a 6.5 in display and a single 48 MP camera that does the work of two.",
    },
    img: "/img/productos/iphone-air-v7.webp",
    galeria: ["/img/productos/iphone-air-v7.webp"],
    colores: [c("azul-cielo", "#C7D7E6", "Azul cielo", "Sky blue"), c("dorado", "#E9DCC3", "Dorado claro", "Light gold"), c("negro", "#1B1B1D", "Negro espacial", "Space black")],
    opciones: [gb(256, 5499000), gb(512, 6499000)],
    specs: {
      es: [["Grosor", "5,6 mm"], ["Pantalla", "6,5 in, 120 Hz"], ["Chip", "A19 Pro"], ["Cámara", "Fusión 48 MP"]],
      en: [["Thickness", "5.6 mm"], ["Display", "6.5 in, 120 Hz"], ["Chip", "A19 Pro"], ["Camera", "48 MP Fusion"]],
    },
  },
  {
    slug: "airpods-pro-3",
    categoria: "airpods",
    nombre: "AirPods Pro 3",
    lema: { es: "Silencio, cuando lo pides.", en: "Silence, on request." },
    descripcion: {
      es: "Cancelación activa de ruido el doble de efectiva, sensor de ritmo cardiaco y hasta 8 h de escucha con una carga. Estuche con USB‑C y altavoz para encontrarlo.",
      en: "Active noise cancellation twice as effective, heart-rate sensing and up to 8 h of listening per charge. USB‑C case with a speaker to find it.",
    },
    img: "/img/productos/airpods-pro-3.webp",
    galeria: ["/img/productos/airpods-pro-3.webp"],
    colores: [c("blanco", "#F4F4F2", "Blanco", "White")],
    opciones: [{ id: "unico", etiqueta: "Estuche USB‑C", gb: 0, precio: 1399000 }],
    specs: {
      es: [["Cancelación de ruido", "Activa, adaptativa"], ["Batería", "8 h (30 h con estuche)"], ["Salud", "Ritmo cardiaco y prueba de audición"], ["Resistencia", "IP57"]],
      en: [["Noise cancellation", "Active, adaptive"], ["Battery", "8 h (30 h with case)"], ["Health", "Heart rate and hearing test"], ["Resistance", "IP57"]],
    },
    nuevo: true,
    destacado: true,
  },
  {
    slug: "airpods-4",
    categoria: "airpods",
    nombre: "AirPods 4",
    lema: { es: "Abiertos, cómodos y con cancelación.", en: "Open fit, comfortable, with ANC." },
    descripcion: {
      es: "Diseño abierto sin almohadillas, audio espacial personalizado y la opción con cancelación activa de ruido.",
      en: "Open design without tips, personalised spatial audio and an option with active noise cancellation.",
    },
    img: "/img/productos/airpods-4.webp",
    galeria: ["/img/productos/airpods-4.webp"],
    colores: [c("blanco", "#F4F4F2", "Blanco", "White")],
    opciones: [
      { id: "base", etiqueta: "Sin cancelación", gb: 0, precio: 799000 },
      { id: "anc", etiqueta: "Con cancelación", gb: 0, precio: 1049000 },
    ],
    specs: {
      es: [["Diseño", "Abierto"], ["Batería", "5 h (30 h con estuche)"], ["Conector", "USB‑C"]],
      en: [["Design", "Open fit"], ["Battery", "5 h (30 h with case)"], ["Port", "USB‑C"]],
    },
  },
  {
    slug: "apple-watch-series-11",
    categoria: "watch",
    nombre: "Apple Watch Series 11",
    lema: { es: "Cambias la correa en dos segundos.", en: "Swap the band in two seconds." },
    descripcion: {
      es: "Pantalla más grande y brillante, hasta 24 h de batería, puntuación de sueño y alertas de presión arterial. Escoge la correa: deportiva, tejida o malla milanesa.",
      en: "Bigger, brighter display, up to 24 h battery, sleep score and blood-pressure alerts. Pick your band: sport, woven or Milanese loop.",
    },
    img: "/img/productos/watch-series-11.webp",
    galeria: ["/img/productos/watch-series-11.webp", "/img/productos/watch-tejida.webp", "/img/productos/watch-milanesa.webp"],
    colores: [
      c("deportiva", "#1E1F22", "Correa deportiva", "Sport band", "/img/productos/watch-series-11.webp"),
      c("tejida", "#B23C12", "Correa tejida", "Woven loop", "/img/productos/watch-tejida.webp"),
      c("milanesa", "#C9C8C4", "Malla milanesa", "Milanese loop", "/img/productos/watch-milanesa.webp"),
    ],
    opciones: [
      { id: "42", etiqueta: "42 mm", gb: 0, precio: 1999000 },
      { id: "46", etiqueta: "46 mm", gb: 0, precio: 2199000 },
    ],
    specs: {
      es: [["Caja", "Titanio, 42 o 46 mm"], ["Batería", "Hasta 24 h"], ["Salud", "ECG, oxígeno, sueño y presión"], ["Resistencia", "WR50"]],
      en: [["Case", "Titanium, 42 or 46 mm"], ["Battery", "Up to 24 h"], ["Health", "ECG, oxygen, sleep and blood pressure"], ["Resistance", "WR50"]],
    },
    nuevo: true,
    destacado: true,
  },
  {
    slug: "apple-watch-ultra-3",
    categoria: "watch",
    nombre: "Apple Watch Ultra 3",
    lema: { es: "Para el páramo y para la maratón.", en: "For the moors and the marathon." },
    descripcion: {
      es: "Caja de titanio de 49 mm, pantalla de 3.000 nits, mensajes por satélite y hasta 42 h de batería.",
      en: "49 mm titanium case, 3,000-nit display, satellite messaging and up to 42 h battery.",
    },
    img: "/img/productos/watch-ultra-3-v8.webp",
    galeria: ["/img/productos/watch-ultra-3-v8.webp"],
    colores: [c("natural", "#B9B4AA", "Titanio natural", "Natural titanium"), c("negro", "#2A2A2C", "Titanio negro", "Black titanium")],
    opciones: [{ id: "49", etiqueta: "49 mm", gb: 0, precio: 4199000 }],
    specs: {
      es: [["Caja", "Titanio, 49 mm"], ["Batería", "Hasta 42 h"], ["Conectividad", "Satélite y 5G"]],
      en: [["Case", "Titanium, 49 mm"], ["Battery", "Up to 42 h"], ["Connectivity", "Satellite and 5G"]],
    },
  },
  {
    slug: "ipad-air",
    categoria: "ipad",
    nombre: "iPad Air",
    lema: { es: "Ligero para el café, rápido para la entrega.", en: "Light for the café, quick for the deadline." },
    descripcion: {
      es: "Chip M3, pantalla Liquid Retina de 11 o 13 in y compatibilidad con Apple Pencil Pro y Magic Keyboard.",
      en: "M3 chip, 11 or 13 in Liquid Retina display, and support for Apple Pencil Pro and Magic Keyboard.",
    },
    img: "/img/productos/ipad-air-v8.webp",
    galeria: ["/img/productos/ipad-air-v8.webp"],
    colores: [c("azul", "#A9BCD0", "Azul", "Blue"), c("gris", "#6E6E73", "Gris espacial", "Space grey"), c("violeta", "#B8A9C9", "Violeta", "Purple")],
    opciones: [gb(128, 3299000), gb(256, 3899000), gb(512, 4999000)],
    specs: {
      es: [["Pantalla", "11 in Liquid Retina"], ["Chip", "M3"], ["Peso", "460 g"]],
      en: [["Display", "11 in Liquid Retina"], ["Chip", "M3"], ["Weight", "460 g"]],
    },
    destacado: true,
  },
  {
    slug: "ipad-pro",
    categoria: "ipad",
    nombre: "iPad Pro",
    lema: { es: "OLED en tándem y 5,1 mm.", en: "Tandem OLED, 5.1 mm thin." },
    descripcion: {
      es: "Chip M5, pantalla Ultra Retina XDR y el cuerpo más delgado de Apple. Para ilustrar, editar video y trabajar sin cables.",
      en: "M5 chip, Ultra Retina XDR display and Apple's thinnest body. For drawing, editing video and working cable-free.",
    },
    img: "/img/productos/ipad-pro-v8.webp",
    galeria: ["/img/productos/ipad-pro-v8.webp"],
    colores: [c("negro", "#2B2B2E", "Negro espacial", "Space black"), c("plata", "#D6D6D3", "Plata", "Silver")],
    opciones: [gb(256, 5499000), gb(512, 6699000), gb(1024, 8899000)],
    specs: {
      es: [["Pantalla", "11 in Ultra Retina XDR"], ["Chip", "M5"], ["Grosor", "5,3 mm"]],
      en: [["Display", "11 in Ultra Retina XDR"], ["Chip", "M5"], ["Thickness", "5.3 mm"]],
    },
  },
  {
    slug: "macbook-air-13",
    categoria: "mac",
    nombre: "MacBook Air 13",
    lema: { es: "Abres, trabajas, 18 horas después lo cierras.", en: "Open it, work, close it 18 hours later." },
    descripcion: {
      es: "Chip M4, 16 GB de memoria unificada de base, cámara de 12 MP con encuadre centrado y diseño sin ventilador: completamente silencioso.",
      en: "M4 chip, 16 GB unified memory as standard, 12 MP Center Stage camera and a fanless, completely silent design.",
    },
    img: "/img/productos/macbook-air-v8.webp",
    galeria: ["/img/productos/macbook-air-v8.webp"],
    colores: [c("plata", "#DADAD7", "Plata", "Silver"), c("azul-cielo", "#BCCCDC", "Azul cielo", "Sky blue"), c("medianoche", "#2E3642", "Medianoche", "Midnight")],
    opciones: [gb(256, 5299000), gb(512, 6299000), gb(1024, 7699000)],
    specs: {
      es: [["Pantalla", "13,6 in Liquid Retina"], ["Chip", "M4, 10 núcleos"], ["Memoria", "16 GB"], ["Batería", "Hasta 18 h"]],
      en: [["Display", "13.6 in Liquid Retina"], ["Chip", "M4, 10-core"], ["Memory", "16 GB"], ["Battery", "Up to 18 h"]],
    },
    destacado: true,
  },
  {
    slug: "macbook-pro-14",
    categoria: "mac",
    nombre: "MacBook Pro 14",
    lema: { es: "Para el render que no puede esperar.", en: "For the render that can't wait." },
    descripcion: {
      es: "Chip M5, pantalla Liquid Retina XDR de 1.600 nits y hasta 24 h de batería. Puertos Thunderbolt, HDMI y lector SD.",
      en: "M5 chip, 1,600-nit Liquid Retina XDR display and up to 24 h battery. Thunderbolt, HDMI and SD card reader.",
    },
    img: "/img/productos/macbook-pro-v8.webp",
    galeria: ["/img/productos/macbook-pro-v8.webp"],
    colores: [c("negro", "#26272A", "Negro espacial", "Space black"), c("plata", "#D4D4D1", "Plata", "Silver")],
    opciones: [gb(512, 8499000), gb(1024, 9899000)],
    specs: {
      es: [["Pantalla", "14,2 in Liquid Retina XDR"], ["Chip", "M5"], ["Memoria", "16 GB"], ["Batería", "Hasta 24 h"]],
      en: [["Display", "14.2 in Liquid Retina XDR"], ["Chip", "M5"], ["Memory", "16 GB"], ["Battery", "Up to 24 h"]],
    },
  },
];

export const porSlug = (slug: string) => productos.find((p) => p.slug === slug);
export const precioDesde = (p: Producto) => Math.min(...p.opciones.map((o) => o.precio));
