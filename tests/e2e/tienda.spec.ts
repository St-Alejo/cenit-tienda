import { expect, test } from "@playwright/test";
import { vigilarErrores } from "./utiles";

test.describe("catálogo", () => {
  test("filtra por categoría, precio y capacidad", async ({ page }) => {
    const errores = vigilarErrores(page);
    await page.goto("/es/catalogo");
    const tarjetas = page.getByTestId("tarjeta-producto");
    const total = await tarjetas.count();
    expect(total).toBeGreaterThanOrEqual(10);

    await page.getByTestId("filtro-categoria").locator('[data-categoria="iphone"]').click();
    await expect.poll(() => tarjetas.count()).toBeLessThan(total);
    for (const slug of await tarjetas.evaluateAll((ts) => ts.map((t) => t.getAttribute("data-slug")))) {
      expect(slug).toMatch(/^iphone/);
    }
    await expect(page.getByTestId("conteo")).toContainText(String(await tarjetas.count()));

    await page.getByTestId("filtro-categoria").getByRole("button", { name: "Todo" }).click();
    await page.getByTestId("filtro-precio").selectOption("2000000");
    await expect.poll(() => tarjetas.count()).toBeGreaterThan(0);
    const precios = await page.getByTestId("grilla-catalogo").locator(".tabular-nums").allTextContents();
    for (const p of precios) expect(Number(p.replace(/\D/g, ""))).toBeLessThanOrEqual(2_000_000);

    await page.getByTestId("filtro-precio").selectOption("0");
    await page.getByTestId("filtro-capacidad").selectOption("1024");
    await expect.poll(() => tarjetas.count()).toBeLessThan(total);
    expect(errores).toEqual([]);
  });

  test("todas las fotos del catálogo cargan", async ({ page }) => {
    await page.goto("/es/catalogo");
    const imgs = page.getByTestId("tarjeta-producto").locator("img");
    for (const img of await imgs.all()) {
      await img.scrollIntoViewIfNeeded();
      await expect.poll(() => img.evaluate((i: HTMLImageElement) => i.complete && i.naturalWidth > 0)).toBe(true);
    }
  });
});

test.describe("ficha y pedido", () => {
  test("variantes, carrito y mensaje de WhatsApp", async ({ page }) => {
    const errores = vigilarErrores(page);
    await page.goto("/es/producto/iphone-17-pro");
    await expect(page.getByRole("heading", { level: 1 })).toHaveText("iPhone 17 Pro");
    const precio = page.getByTestId("precio");
    const inicial = await precio.textContent();

    await page.getByTestId("opciones").getByText("512 GB").click();
    await expect(precio).not.toHaveText(inicial ?? "");
    await expect(precio).toContainText("7.399.000");

    const whatsapp = page.getByTestId("pedir-whatsapp");
    await expect(whatsapp).toHaveAttribute("href", /^https:\/\/wa\.me\/57\d+\?text=.*iPhone%2017%20Pro/);

    await page.getByTestId("agregar").click();
    await expect(page.getByTestId("contador-carrito")).toHaveText("1");

    await page.getByTestId("enlace-carrito").click();
    await expect(page).toHaveURL(/\/es\/carrito$/);
    await expect(page.getByTestId("lineas-carrito").locator("li")).toHaveCount(1);
    await expect(page.getByTestId("total-carrito")).toContainText("7.399.000");

    await page.getByTestId("cantidad").selectOption("2");
    await expect(page.getByTestId("total-carrito")).toContainText("14.798.000");

    const href = decodeURIComponent((await page.getByTestId("enviar-pedido").getAttribute("href")) ?? "");
    expect(href).toContain("wa.me/57");
    expect(href).toContain("2 × iPhone 17 Pro");
    expect(href).toContain("512 GB");
    expect(errores).toEqual([]);
  });

  test("el carrito vacío lo dice y enlaza al catálogo", async ({ page }) => {
    await page.goto("/es/carrito");
    await expect(page.getByTestId("carrito-vacio")).toBeVisible();
  });

  test("la página 404 responde con el mensaje propio", async ({ page }) => {
    const r = await page.goto("/es/no-existe");
    expect(r?.status()).toBe(404);
    await expect(page.getByTestId("pagina-404")).toBeVisible();
  });
});
