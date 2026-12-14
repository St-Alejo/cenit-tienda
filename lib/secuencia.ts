/**
 * Motor de secuencias de fotogramas sobre un <canvas> (sin GSAP: quien lo usa decide el Ã­ndice).
 *
 * - Lee `manifest.json` de la carpeta base: total de fotogramas y, por variante (`l`/`landscape`
 *   horizontal, `p`/`portrait` vertical), carpeta y medidas. Acepta `total`, `frames` o `count`, y
 *   nombres con `{n}` o con `{dir}/%04d`.
 * - Carga progresiva: primero 1 de cada 8 fotogramas, luego 1 de cada 4, 1 de cada 2 y el resto;
 *   seis descargas a la vez, cada una decodificada antes de contar como lista.
 * - Pinta con ajuste `cover` y DPR `min(devicePixelRatio, 2)`; solo repinta si cambiÃ³ el Ã­ndice
 *   (o el fotograma mÃ¡s cercano disponible). Mientras falte el pedido, pinta el mÃ¡s cercano ya cargado.
 */

type Variante = "l" | "p";
type Medidas = { ancho?: number; alto?: number; total?: number; frames?: number; count?: number; dir?: string };
type Manifest = Medidas & {
  l?: Medidas;
  p?: Medidas;
  landscape?: Medidas;
  portrait?: Medidas;
  /** PatrÃ³n con {dir} y %0Nd (estilo printf), p. ej. "{dir}/%04d.webp". */
  pattern?: string;
  pad?: number;
  start?: number;
  /** PatrÃ³n de nombre con {n} (Ã­ndice desde 1, rellenado a `digitos`). Por defecto Â«{n}.webpÂ». */
  patron?: string;
  digitos?: number;
  ext?: string;
  /** Color de fondo con el que se compusieron los fotogramas. */
  fondo?: string;
};

const CONCURRENCIA = 6;
const PASOS = [8, 4, 2, 1];

const totalDe = (m?: Medidas) => m?.total ?? m?.frames ?? m?.count;

export const varianteActual = (): Variante =>
  matchMedia("(max-width: 767px), (orientation: portrait)").matches ? "p" : "l";

export class Secuencia {
  private ctx: CanvasRenderingContext2D | null;
  private manifest: Manifest | null = null;
  private variante: Variante = varianteActual();
  private imgs: (HTMLImageElement | null)[] = [];
  private pedido = 0;
  private pintado = -1;
  private generacion = 0;
  private destruida = false;
  private cargando = false;
  total = 0;
  /** Se llama cuando el primer fotograma se pinta (para ocultar el pÃ³ster) y en cada avance de carga. */
  onProgreso?: (listos: number, total: number) => void;
  onFallo?: () => void;
  /**
   * Ajuste en la variante vertical: «cover» recorta como object-fit; «ancho» encaja la imagen a
   * lo ancho y rellena arriba y abajo con el fondo del manifest (el producto nunca se corta).
   */
  ajusteP: "cover" | "ancho" = "cover";
  /** Posición vertical (0 arriba, 1 abajo) de la imagen cuando sobra alto con «ancho». */
  alineaP = 0.5;
  /** Escala extra (≤1) del fotograma con «ancho», para dejar aire a los textos. */
  escalaP = 1;
  /** Alto máximo del fotograma con «ancho», como fracción del lienzo (tabletas en vertical). */
  altoMaxP = 1;

  constructor(
    private lienzo: HTMLCanvasElement,
    private base: string,
  ) {
    this.ctx = lienzo.getContext("2d", { alpha: false });
  }

  async preparar() {
    try {
      const r = await fetch(`${this.base}/manifest.json`, { cache: "force-cache" });
      if (!r.ok) throw new Error(String(r.status));
      this.manifest = (await r.json()) as Manifest;
      this.total = totalDe(this.medidas()) ?? totalDe(this.manifest) ?? 0;
      if (!this.total) throw new Error("manifest sin total");
      this.imgs = new Array(this.total).fill(null);
      this.medir();
      return true;
    } catch {
      this.onFallo?.();
      return false;
    }
  }

  private medidas(): Medidas | undefined {
    const m = this.manifest!;
    return this.variante === "l" ? (m.landscape ?? m.l) : (m.portrait ?? m.p);
  }

  private url(i: number) {
    const m = this.manifest!;
    const dir = this.medidas()?.dir ?? this.variante;
    if (m.pattern) {
      const nombre = m.pattern
        .replace("{dir}", dir)
        .replace(/%0(\d+)d/, (_, d: string) => String(i + (m.start ?? 1)).padStart(Number(d), "0"));
      return `${this.base}/${nombre}`;
    }
    const digitos = m.digitos ?? m.pad ?? 4;
    const n = String(i + (m.start ?? 1)).padStart(digitos, "0");
    const nombre = (m.patron ?? `{n}.${m.ext ?? "webp"}`).replace("{n}", n);
    return `${this.base}/${dir}/${nombre}`;
  }

  /** Descarga progresiva por pasos; se puede llamar varias veces (no duplica). */
  async cargar() {
    if (this.cargando || !this.manifest) return;
    this.cargando = true;
    const gen = this.generacion;
    const vistos = new Set<number>();
    const orden: number[] = [];
    for (const paso of PASOS)
      for (let i = 0; i < this.total; i += paso)
        if (!vistos.has(i)) {
          vistos.add(i);
          orden.push(i);
        }
    if (!vistos.has(this.total - 1)) orden.push(this.total - 1);

    let siguiente = 0;
    let listos = 0;
    let fallos = 0;
    const trabajador = async () => {
      while (siguiente < orden.length) {
        const i = orden[siguiente++];
        if (gen !== this.generacion || this.destruida) return;
        const img = new Image();
        img.decoding = "async";
        img.src = this.url(i);
        try {
          await img.decode();
          if (gen !== this.generacion || this.destruida) return;
          this.imgs[i] = img;
          listos++;
          this.onProgreso?.(listos, this.total);
          // Si llegÃ³ uno mÃ¡s cercano al pedido, se repinta.
          this.pintar(this.pedido, true);
        } catch {
          fallos++;
          if (fallos > 8 && listos === 0) {
            this.onFallo?.();
            return;
          }
        }
      }
    };
    await Promise.all(Array.from({ length: CONCURRENCIA }, trabajador));
    this.cargando = false;
  }

  private cercano(i: number) {
    if (this.imgs[i]) return i;
    for (let d = 1; d < this.total; d++) {
      if (i - d >= 0 && this.imgs[i - d]) return i - d;
      if (i + d < this.total && this.imgs[i + d]) return i + d;
    }
    return -1;
  }

  /** Pinta el fotograma `i` (o el mÃ¡s cercano cargado). Devuelve el Ã­ndice realmente pintado. */
  pintar(i: number, forzar = false) {
    if (!this.ctx || !this.total) return -1;
    this.pedido = Math.max(0, Math.min(this.total - 1, Math.round(i)));
    const real = this.cercano(this.pedido);
    if (real < 0 || (real === this.pintado && !forzar)) return this.pintado;
    if (real === this.pintado && forzar) return real;
    const img = this.imgs[real]!;
    const { width: w, height: h } = this.lienzo;
    const eAncho = Math.min((w / img.naturalWidth) * this.escalaP, (h * this.altoMaxP) / img.naturalHeight);
    const porAncho = this.variante === "p" && this.ajusteP === "ancho" && img.naturalHeight * eAncho <= h;
    const escala = porAncho ? eAncho : Math.max(w / img.naturalWidth, h / img.naturalHeight);
    const dw = img.naturalWidth * escala;
    const dh = img.naturalHeight * escala;
    if (porAncho) {
      this.ctx.fillStyle = this.manifest?.fondo ?? "#000";
      this.ctx.fillRect(0, 0, w, h);
    }
    this.ctx.drawImage(img, (w - dw) / 2, porAncho ? (h - dh) * this.alineaP : (h - dh) / 2, dw, dh);
    this.pintado = real;
    return real;
  }

  get indicePintado() {
    return this.pintado;
  }

  /** Ajusta el lienzo a su caja CSS; si cambiÃ³ la orientaciÃ³n, cambia de variante y recarga. */
  medir() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = Math.max(1, Math.round(this.lienzo.clientWidth * dpr));
    const h = Math.max(1, Math.round(this.lienzo.clientHeight * dpr));
    if (this.lienzo.width !== w || this.lienzo.height !== h) {
      this.lienzo.width = w;
      this.lienzo.height = h;
    }
    const v = varianteActual();
    if (this.manifest && v !== this.variante) {
      this.variante = v;
      this.generacion++;
      this.cargando = false;
      this.total = totalDe(this.medidas()) ?? totalDe(this.manifest) ?? this.total;
      this.imgs = new Array(this.total).fill(null);
      void this.cargar();
    }
    this.pintado = -1;
    this.pintar(this.pedido);
  }

  destruir() {
    this.destruida = true;
    this.generacion++;
    this.imgs = [];
  }
}
