import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

const RUTAS = ["/es", "/en", "/es/catalogo", "/es/producto/iphone-17-pro", "/es/carrito"];

test.describe("accesibilidad (axe)", () => {
  test.skip(({ browserName }) => browserName !== "chromium", "una pasada basta");

  for (const ruta of RUTAS) {
    test(`sin fallos graves en ${ruta}`, async ({ page }) => {
      await page.goto(`${ruta}?estatico=1`);
      // La barra cambia de tema con una transición de color: se mide cuando ha terminado.
      await page.waitForTimeout(1200);
      const r = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21aa"]).analyze();
      const graves = r.violations
        .filter((v) => v.impact === "serious" || v.impact === "critical")
        .map((v) => `${v.id}: ${v.nodes.map((n) => n.target.join(" ")).slice(0, 3).join(" | ")}`);
      expect(graves).toEqual([]);
    });
  }
});
