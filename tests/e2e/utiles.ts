import { expect, type Page } from "@playwright/test";

/** Recoge errores de consola y de página para comprobar al final que no hubo ninguno. */
export function vigilarErrores(page: Page) {
  const errores: string[] = [];
  page.on("pageerror", (e) => errores.push(e.message));
  page.on("console", (m) => {
    if (m.type() === "error") errores.push(m.text());
  });
  return errores;
}

/** Lleva el scroll a una fracción (0..1) del recorrido fijado de una secuencia. */
export async function irA(page: Page, testId: string, fraccion: number) {
  await page.evaluate(
    ([id, f]) => {
      const sec = document.querySelector<HTMLElement>(`[data-testid="${id}"]`)!;
      const rec = sec.querySelector<HTMLElement>("[data-seq-recorrido]") ?? sec;
      const y = rec.getBoundingClientRect().top + scrollY + f * Math.max(0, rec.offsetHeight - innerHeight);
      const lenis = (window as unknown as { __lenis?: { scrollTo: (y: number, o: object) => void } }).__lenis;
      if (lenis) lenis.scrollTo(y, { immediate: true, force: true });
      else scrollTo(0, y);
    },
    [testId, fraccion] as const,
  );
}

/** Fotograma que la secuencia está pintando ahora. */
export async function fotograma(page: Page, testId: string) {
  return Number((await page.getByTestId(testId).getAttribute("data-fotograma")) ?? -1);
}

export async function esperarFotograma(page: Page, testId: string, cumple: (n: number) => boolean) {
  let ultimo = -1;
  await expect
    .poll(
      async () => {
        ultimo = await fotograma(page, testId);
        return cumple(ultimo);
      },
      { timeout: 15_000, message: `${testId}: el fotograma no llegó al valor esperado` },
    )
    .toBe(true)
    .catch((e: Error) => {
      throw new Error(`${e.message} (último fotograma: ${ultimo})`);
    });
}
