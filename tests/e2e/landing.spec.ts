import { expect, test } from "@playwright/test";
import { esperarFotograma, irA, vigilarErrores } from "./utiles";

const SECUENCIAS = [
  { id: "seq-iphone", total: 84 },
  { id: "seq-airpods", total: 160 },
  { id: "seq-watch", total: 160 },
];

test.describe("landing", () => {
  test("el hero muestra el titular completo y los CTA", async ({ page }) => {
    const errores = vigilarErrores(page);
    await page.goto("/es");
    const h1 = page.getByRole("heading", { level: 1 });
    await expect(h1).toContainText("Lo que quieres");
    await expect(h1).toContainText("en su punto más alto");
    // Las dos líneas terminan reveladas (opacidad 1, sin desplazamiento).
    for (const linea of await h1.locator(".revela").all()) {
      await expect(linea).toHaveClass(/visto/);
      await expect(linea).toHaveCSS("opacity", "1");
    }
    await expect(page.getByTestId("cta-catalogo")).toHaveAttribute("href", "/es/catalogo");
    expect(errores).toEqual([]);
  });

  test("el clip del hero se reproduce en bucle sobre el póster", async ({ page, browserName }) => {
    test.skip(browserName !== "chromium", "WebKit de Playwright en Windows no reproduce video");
    await page.goto("/es");
    const video = page.getByTestId("hero-video");
    await expect(video).toHaveAttribute("loop", "");
    await expect
      .poll(() => video.evaluate((v: HTMLVideoElement) => !v.paused && v.readyState >= 2 && v.currentTime > 0), { timeout: 15_000 })
      .toBe(true);
    // El video elegido corresponde a la orientación de la pantalla.
    const src = await video.evaluate((v: HTMLVideoElement) => v.currentSrc);
    const vertical = await page.evaluate(() => matchMedia("(max-width: 767px), (orientation: portrait)").matches);
    expect(src).toMatch(vertical ? /hero-p\.webm$/ : /hero\.webm$/);
  });

  test("las secuencias avanzan con el scroll y retroceden al volver", async ({ page }) => {
    const errores = vigilarErrores(page);
    await page.goto("/es");
    for (const s of SECUENCIAS) {
      await irA(page, s.id, 0.5);
      await esperarFotograma(page, s.id, (n) => n > s.total * 0.3 && n < s.total * 0.7);
      await irA(page, s.id, 1);
      await esperarFotograma(page, s.id, (n) => n >= s.total * 0.95);
    }
    // De vuelta hacia arriba, en orden inverso.
    for (const s of [...SECUENCIAS].reverse()) {
      await irA(page, s.id, 0.1);
      await esperarFotograma(page, s.id, (n) => n < s.total * 0.2);
    }
    await page.evaluate(() => scrollTo(0, 0));
    await expect(page.getByTestId("hero")).toBeInViewport();
    expect(errores).toEqual([]);
  });

  test("el selector de color del iPhone cambia la secuencia", async ({ page }) => {
    await page.goto("/es");
    const selector = page.getByTestId("selector-color-iphone");
    test.skip((await selector.count()) === 0, "solo hay un color renderizado");
    await irA(page, "seq-iphone", 0.4);
    const seq = page.getByTestId("seq-iphone");
    await expect(seq).toHaveAttribute("data-secuencia", /iphone-naranja/);
    // Clic real (sin force): falla si el lienzo tapa las muestras.
    await selector.locator("label").nth(1).click();
    await expect(seq).toHaveAttribute("data-secuencia", /iphone-azul/);
    await esperarFotograma(page, "seq-iphone", (n) => n > 20);
  });

  test("las fichas del Watch saltan a cada correa", async ({ page }) => {
    await page.goto("/es");
    await irA(page, "seq-watch", 0.1);
    await page.getByTestId("watch-fichas").locator("button").nth(2).click();
    await esperarFotograma(page, "seq-watch", (n) => n > 150);
    await page.getByTestId("watch-fichas").locator("button").nth(0).click();
    await esperarFotograma(page, "seq-watch", (n) => n < 20);
  });

  test("el cierre termina en naranja con el botón de WhatsApp", async ({ page }) => {
    await page.goto("/es");
    await page.getByTestId("cierre").scrollIntoViewIfNeeded();
    await page.evaluate(() => {
      const c = document.querySelector<HTMLElement>('[data-testid="cierre"]')!;
      scrollTo(0, c.getBoundingClientRect().top + scrollY + c.offsetHeight - innerHeight);
    });
    const cta = page.getByTestId("cta-whatsapp-cierre");
    await expect(cta).toBeInViewport();
    await expect(cta).toHaveAttribute("href", /^https:\/\/wa\.me\/57\d+\?text=/);
  });

  test("cambia de idioma y conserva la ruta", async ({ page, viewport }) => {
    await page.goto("/es/catalogo");
    if ((viewport?.width ?? 0) < 640) {
      await page.getByTestId("boton-menu").click();
      await page.getByTestId("menu-movil").getByRole("link", { name: /English|EN/i }).click();
    } else {
      await page.getByTestId("cambio-idioma").click();
    }
    await expect(page).toHaveURL(/\/en\/catalog$/);
    await expect(page.getByRole("heading", { level: 1 })).toHaveText(/Catalog|Shop/i);
    await expect(page.locator("html")).toHaveAttribute("lang", "en");
  });
});

test.describe("menú móvil", () => {
  test.beforeEach(({ viewport }) => {
    test.skip((viewport?.width ?? 0) >= 1024, "el menú solo existe en pantallas pequeñas");
  });

  test("abre, navega y se cierra", async ({ page }) => {
    await page.goto("/es");
    const boton = page.getByTestId("boton-menu");
    const menu = page.getByTestId("menu-movil");
    await expect(menu).toBeHidden();
    await boton.click();
    await expect(boton).toHaveAttribute("aria-expanded", "true");
    await expect(menu).toBeVisible();
    await menu.getByRole("link", { name: "Catálogo" }).click();
    await expect(page).toHaveURL(/\/es\/catalogo$/);
    await expect(menu).toBeHidden();
  });
});

test.describe("movimiento reducido", () => {
  test.use({ reducedMotion: "reduce" });

  test("sin pins ni animaciones: todo el texto queda a la vista", async ({ page }) => {
    const errores = vigilarErrores(page);
    await page.goto("/es");
    await expect(page.locator("html")).not.toHaveClass(/\bmov\b/);
    await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
    // El clip del hero no se descarga: queda el póster fijo.
    await page.waitForLoadState("load");
    await page.waitForTimeout(1500);
    expect(await page.getByTestId("hero-video").locator("source").count()).toBe(0);
    await expect(page.locator(".hero-img")).toBeVisible();
    // Las secuencias no se fijan: su altura es la de su contenido, no cientos de vh.
    const alto = await page.getByTestId("seq-iphone").evaluate((e) => e.getBoundingClientRect().height);
    const pantalla = page.viewportSize()!.height;
    expect(alto).toBeLessThan(pantalla * 3);
    await page.getByTestId("cierre").scrollIntoViewIfNeeded();
    await expect(page.getByTestId("cta-whatsapp-cierre")).toBeVisible();
    expect(errores).toEqual([]);
  });
});

test.describe("menú: catálogo a la vista", () => {
  for (const [lang, texto, ruta] of [
    ["es", "Catálogo", /\/es\/catalogo$/],
    ["en", "Catalog", /\/en\/catalog(o)?$/],
  ] as const) {
    test(`enlace visible sin abrir el menú (${lang})`, async ({ page, viewport }) => {
      await page.goto(`/${lang}`);
      const enlace = page
        .getByTestId(viewport && viewport.width >= 1024 ? "nav-catalogo" : "nav-catalogo-movil");
      await expect(enlace).toBeVisible();
      await expect(enlace).toHaveText(texto);
      await expect(page.getByTestId("menu-movil")).toBeHidden();
      await enlace.click();
      await expect(page).toHaveURL(ruta);
      await expect(page.getByTestId("tarjeta-producto").first()).toBeVisible();
    });
  }
});
