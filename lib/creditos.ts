/**
 * Créditos de las fotos de producto (Wikimedia Commons). Las fichas son recortes de la foto
 * original sobre el fondo de la tienda; el producto no se retoca. Las adaptaciones de fotos
 * CC BY-SA se publican con la misma licencia. Detalle en CREDITOS.md.
 */
/** ia: la correa se cambió con IA sobre la foto real; el reloj no se tocó. */
/** limpia: foto real de un teléfono en la mano; la IA quitó la mano y la etiqueta de seguridad. */
export type Credito = { autor: string; licencia: string; licenciaUrl: string; fuente: string; ia?: boolean; limpia?: boolean };

export const CREDITOS: Record<string, Credito> = {
  "/img/productos/iphone-17-pro-naranja-v7.webp": {
    autor: "AzureSaturn",
    licencia: "CC0",
    licenciaUrl: "https://creativecommons.org/publicdomain/zero/1.0/deed.en",
    fuente: "https://commons.wikimedia.org/wiki/File:IPhone_17_Pro_Max_(Cosmic_Orange)_-_Backside.jpg",
    limpia: true,
  },
  "/img/productos/iphone-17-pro-azul-v7.webp": {
    autor: "茅野ふたば",
    licencia: "CC BY-SA 4.0",
    licenciaUrl: "https://creativecommons.org/licenses/by-sa/4.0",
    fuente: "https://commons.wikimedia.org/wiki/File:IPhone_17_Pro.jpg",
  },
  "/img/productos/iphone-17-pro-plata-v7.webp": {
    autor: "茅野ふたば",
    licencia: "CC BY-SA 4.0",
    licenciaUrl: "https://creativecommons.org/licenses/by-sa/4.0",
    fuente: "https://commons.wikimedia.org/wiki/File:IPhone_17_Pro_Max.jpg",
  },
  "/img/productos/iphone-17-v7.webp": {
    autor: "AzureSaturn",
    licencia: "CC0",
    licenciaUrl: "https://creativecommons.org/publicdomain/zero/1.0/deed.en",
    fuente: "https://commons.wikimedia.org/wiki/File:IPhone_17_(Lavender)_-_Backside.jpg",
    limpia: true,
  },
  "/img/productos/iphone-air-v7.webp": {
    autor: "茅野ふたば",
    licencia: "CC BY-SA 4.0",
    licenciaUrl: "https://creativecommons.org/licenses/by-sa/4.0",
    fuente: "https://commons.wikimedia.org/wiki/File:IPhone_Air_backside.jpg",
    limpia: true,
  },
  "/img/productos/airpods-pro-3.webp": {
    autor: "Auggie G",
    licencia: "CC BY 3.0",
    licenciaUrl: "https://creativecommons.org/licenses/by/3.0",
    fuente: "https://commons.wikimedia.org/wiki/File:AirPods_Pro_3_with_case.jpg",
  },
  "/img/productos/airpods-4.webp": {
    autor: "SimplyPops",
    licencia: "CC0",
    licenciaUrl: "https://creativecommons.org/publicdomain/zero/1.0/deed.en",
    fuente: "https://commons.wikimedia.org/wiki/File:AirPods_4_ANC_and_case.jpg",
  },
  "/img/productos/watch-series-11.webp": {
    autor: "KK IN HK",
    licencia: "Public domain",
    licenciaUrl: "https://commons.wikimedia.org/wiki/Commons:Licensing#Material_in_the_public_domain",
    fuente: "https://commons.wikimedia.org/wiki/File:Apple_Watch_Series_10.png",
  },
  "/img/productos/watch-tejida.webp": {
    autor: "KK IN HK",
    licencia: "Public domain",
    licenciaUrl: "https://commons.wikimedia.org/wiki/Commons:Licensing#Material_in_the_public_domain",
    fuente: "https://commons.wikimedia.org/wiki/File:Apple_Watch_Series_10.png",
    ia: true,
  },
  "/img/productos/watch-milanesa.webp": {
    autor: "KK IN HK",
    licencia: "Public domain",
    licenciaUrl: "https://commons.wikimedia.org/wiki/Commons:Licensing#Material_in_the_public_domain",
    fuente: "https://commons.wikimedia.org/wiki/File:Apple_Watch_Series_10.png",
    ia: true,
  },
  "/img/productos/watch-ultra-3.webp": {
    autor: "Genetichazzard",
    licencia: "CC BY-SA 4.0",
    licenciaUrl: "https://creativecommons.org/licenses/by-sa/4.0",
    fuente: "https://commons.wikimedia.org/wiki/File:Apple_Watch_Ultra_Series_3_Natural_Titanium_Case.jpg",
  },
  "/img/productos/ipad-air.webp": {
    autor: "茅野ふたば",
    licencia: "CC BY-SA 4.0",
    licenciaUrl: "https://creativecommons.org/licenses/by-sa/4.0",
    fuente: "https://commons.wikimedia.org/wiki/File:IPad_Air_11-inch_(M3).jpg",
  },
  "/img/productos/ipad-pro.webp": {
    autor: "P1898",
    licencia: "CC BY 4.0",
    licenciaUrl: "https://creativecommons.org/licenses/by/4.0",
    fuente: "https://commons.wikimedia.org/wiki/File:Apple_iPad_Pro_11-inch_2026-08-09_M5-powered_01.jpg",
  },
  "/img/productos/macbook-air.webp": {
    autor: "AzureSaturn",
    licencia: "CC0",
    licenciaUrl: "https://creativecommons.org/publicdomain/zero/1.0/deed.en",
    fuente: "https://commons.wikimedia.org/wiki/File:MacBook_Air_(13-inch,_M4,_Silver).jpg",
  },
  "/img/productos/macbook-pro.webp": {
    autor: "AzureSaturn",
    licencia: "CC0",
    licenciaUrl: "https://creativecommons.org/publicdomain/zero/1.0/deed.en",
    fuente: "https://commons.wikimedia.org/wiki/File:MacBook_Pro_(14-inch,_M5,_Space_Black).jpg",
  },
};
