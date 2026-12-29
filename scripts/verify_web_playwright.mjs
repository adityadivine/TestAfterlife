/**
 * Multi-viewport Playwright verification script (optional, requires playwright installed).
 * Usage:
 *   npm run build
 *   npx vite preview --port 4173 --strictPort &
 *   node scripts/verify_web_playwright.mjs http://127.0.0.1:4173
 */
import fs from "node:fs";
import path from "node:path";

const VIEWPORTS = [
  { width: 1920, height: 1080 },
  { width: 1440, height: 900 },
  { width: 1280, height: 720 },
  { width: 768, height: 1024 },
  { width: 390, height: 844 },
  { width: 360, height: 800 },
];

const targetUrl = process.argv[2] || "http://127.0.0.1:4173";
const outDir = path.resolve("docs/screenshots");
fs.mkdirSync(outDir, { recursive: true });

let chromium;
try {
  ({ chromium } = await import("playwright"));
} catch {
  console.error("Playwright is not installed. Run: npm install -D playwright && npx playwright install chromium");
  process.exit(1);
}

const browser = await chromium.launch();
try {
  for (const vp of VIEWPORTS) {
    const page = await browser.newPage({ viewport: vp });
    await page.goto(targetUrl, { waitUntil: "networkidle" });
    await page.screenshot({
      path: path.join(outDir, `workbench-${vp.width}x${vp.height}.png`),
      fullPage: true,
    });
    const hasOverflow = await page.evaluate(
      () => document.documentElement.scrollWidth > window.innerWidth + 1,
    );
    console.log(`${vp.width}x${vp.height}: overflow=${hasOverflow}`);
    await page.close();
  }
} finally {
  await browser.close();
}
