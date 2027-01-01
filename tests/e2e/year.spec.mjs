// The footer © follows the calendar by itself, on every page of the site
// (all blog posts and app privacy pages too).
import { test, expect } from "@playwright/test";
import { readdirSync } from "fs";
import { fileURLToPath } from "url";

const ROOT = fileURLToPath(new URL("../../", import.meta.url));
const html = (dir) =>
  readdirSync(ROOT + dir).filter((f) => f.endsWith(".html")).map((f) => dir + f);
const ALL = [
  ...html(""),
  ...html("blog/"),
  ...["crucidev", "mentalload", "pienogiusto"].flatMap((app) => html(app + "/privacy/")),
];

test("il © del piè di pagina dice l'anno in corso", async ({ page }) => {
  test.setTimeout(300_000);
  // a year no page has written in its HTML
  await page.clock.setFixedTime(new Date("2031-06-15T12:00:00"));
  // only the page and its scripts matter here
  await page.route(/\.(png|jpe?g|webp|svg|woff2?|css)(\?.*)?$/, (route) => route.abort());
  const wrong = [];
  for (const path of ALL) {
    await page.goto(path, { waitUntil: "domcontentloaded" });
    const lines = await page.locator("footer p", { hasText: "©" }).allTextContents();
    if (lines.join("|") !== "© 2031 Pikobit. Tutti i diritti riservati.")
      wrong.push(`${path}: ${lines.join("|")}`);
  }
  expect(wrong).toEqual([]);
});
