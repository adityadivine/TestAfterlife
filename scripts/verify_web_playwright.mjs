/**
 * Multi-viewport Playwright verification script.
 * Fails with non-zero exit code on unexpected console errors or horizontal overflow.
 * Usage:
 *   npm run build
 *   npx vite preview --port 4173 --strictPort &
 *   node scripts/verify_web_playwright.mjs http://127.0.0.1:4173
 */
import fs from "node:fs";
import path from "node:path";

const VIEWPORTS = [
  { width: 1440, height: 900 },
  { width: 768, height: 1024 },
  { width: 440, height: 956 },
];

const ROUTES = ["/", "/survival", "/graveyard", "/genealogy", "/assertions", "/about", "/contact"];

const targetUrl = (process.argv[2] || "http://127.0.0.1:4173").replace(/\/+$/, "");
const outDir = path.resolve("docs/screenshots");
fs.mkdirSync(outDir, { recursive: true });

let chromium;
try {
  ({ chromium } = await import("playwright"));
} catch {
  console.error("Playwright is not installed. Run: npm install --no-save playwright && npx playwright install chromium");
  process.exit(1);
}

const failures = [];
const browser = await chromium.launch();
try {
  for (const vp of VIEWPORTS) {
    const page = await browser.newPage({ viewport: vp });
    const badResponses = [];
    const consoleErrors = [];
    page.on("response", (res) => {
      if (res.status() >= 400) {
        badResponses.push(`${res.status()} ${res.url()}`);
      }
    });
    page.on("console", (msg) => {
      if (msg.type() === "error") consoleErrors.push(msg.text());
    });
    for (const route of ROUTES) {
      await page.goto(`${targetUrl}/#${route}`, { waitUntil: "networkidle" });
      const hasOverflow = await page.evaluate(
        () => document.documentElement.scrollWidth > window.innerWidth + 1,
      );
      if (hasOverflow) {
        failures.push(`${vp.width}x${vp.height} #${route}: horizontal overflow detected`);
      }
      if (route === "/" || route === "/survival") {
        const slug = route === "/" ? "landing" : "survival";
        await page.screenshot({
          path: path.join(outDir, `${slug}-${vp.width}x${vp.height}.png`),
          fullPage: route === "/",
        });
      }
      console.log(`${vp.width}x${vp.height} #${route}: overflow=${hasOverflow}`);
    }
    const nonFaviconBad = badResponses.filter((r) => !r.endsWith("/favicon.ico"));
    if (nonFaviconBad.length > 0) {
      failures.push(`${vp.width}x${vp.height}: HTTP errors: ${nonFaviconBad.join(" | ")}`);
    } else if (badResponses.length > 0) {
      console.log(`${vp.width}x${vp.height}: ignored implicit favicon.ico probe (${badResponses.join(", ")})`);
    }
    const realConsoleErrors = consoleErrors.filter(
      (msg) => !(badResponses.length > 0 && nonFaviconBad.length === 0 && msg.includes("404 (Not Found)")),
    );
    if (realConsoleErrors.length > 0) {
      failures.push(`${vp.width}x${vp.height}: console errors: ${realConsoleErrors.join(" | ")}`);
    }
    await page.close();
  }
} finally {
  await browser.close();
}

if (failures.length > 0) {
  console.error("Playwright verification FAILED:");
  for (const f of failures) console.error(`  - ${f}`);
  process.exit(1);
}

console.log(`Playwright verification PASSED (${VIEWPORTS.length} viewports x ${ROUTES.length} routes, 0 failures).`);
