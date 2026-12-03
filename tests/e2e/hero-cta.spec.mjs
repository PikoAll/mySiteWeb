// The home has a "Contattami" button above the fold on a phone.
import { test, expect } from "@playwright/test";

test.use({ viewport: { width: 390, height: 844 } });

test("home: Contattami button is visible above the fold at 390x844 after closing the banner", async ({ page }) => {
  await page.goto("index.html");
  const close = page.getByRole("button", { name: "Rifiuta" });
  if (await close.isVisible()) await close.click();
  const cta = page.locator('.intro-container a.hero-cta[href$="contact.html"]');
  await expect(cta).toBeVisible();
  await expect(cta).toHaveText(/Contattami/);
  const box = await cta.boundingBox();
  expect(box.y + box.height).toBeLessThan(844);
});
