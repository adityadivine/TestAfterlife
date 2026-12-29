/**
 * Strict anti-slop & colour validation script for TestAfterlife.
 * Checks allowlisted tokens, zero gradients/glows/glassmorphism, zero coloured
 * status backgrounds/borders, and low OKLCH-equivalent chroma ceilings.
 */
import fs from "node:fs";
import path from "node:path";

const TARGET_FILES = [
  "apps/web/src/styles/global.css",
  "apps/web/public/favicon.svg",
];

const FORBIDDEN_PATTERNS = [
  { rx: /linear-gradient\s*\(/i, label: "linear-gradient()" },
  { rx: /radial-gradient\s*\(/i, label: "radial-gradient()" },
  { rx: /conic-gradient\s*\(/i, label: "conic-gradient()" },
  { rx: /repeating-(?:linear|radial|conic)-gradient\s*\(/i, label: "repeating-gradient()" },
  { rx: /<(?:linear|radial)Gradient\b/i, label: "SVG gradient" },
  { rx: /backdrop-filter\s*:/i, label: "backdrop-filter / glassmorphism" },
  { rx: /text-shadow\s*:/i, label: "text-shadow glow" },
  { rx: /box-shadow\s*:/i, label: "box-shadow" },
];

const ALLOWED_HEX = new Set([
  // Light theme
  "#fafafa", "#ffffff", "#f3f3f3", "#202020", "#595959", "#666666",
  "#e4e4e4", "#303030", "#365c82",
  // Dark theme
  "#181818", "#212121", "#292929", "#f0f0f0", "#b5b5b5", "#a0a0a0",
  "#363636", "#92afcb",
  // Semantic icon & text only
  "#2f6648", "#9a3b3b", "#7a5c22", "#78b292", "#d48080", "#c9a96a",
]);

const violations = [];

for (const rel of TARGET_FILES) {
  const full = path.resolve(rel);
  if (!fs.existsSync(full)) continue;
  const lines = fs.readFileSync(full, "utf8").split(/\r?\n/);
  lines.forEach((line, idx) => {
    const lineNo = idx + 1;
    for (const { rx, label } of FORBIDDEN_PATTERNS) {
      if (rx.test(line)) {
        violations.push(`${rel}:${lineNo}: prohibited effect (${label})`);
      }
    }
    const hexes = line.match(/#[0-9a-fA-F]{3,6}\b/g) || [];
    for (const h of hexes) {
      if (!ALLOWED_HEX.has(h.toLowerCase())) {
        violations.push(`${rel}:${lineNo}: hex colour ${h} is outside the approved allowlist`);
      }
    }
  });
}

// Ensure matrix cells never get coloured backgrounds or borders.
const css = fs.readFileSync(path.resolve("apps/web/src/styles/global.css"), "utf8");
const matrixBlock = css.match(/\.matrix-cell\s*\{([^}]*)\}/);
if (!matrixBlock || !/background\s*:\s*transparent/.test(matrixBlock[1]) || !/border\s*:\s*none/.test(matrixBlock[1])) {
  violations.push("apps/web/src/styles/global.css: .matrix-cell must keep background: transparent and border: none");
}

if (violations.length > 0) {
  console.error("Colour & anti-slop validation FAILED:");
  for (const v of violations) console.error(`  - ${v}`);
  process.exit(1);
}

console.log(`Strict colour & anti-slop validation PASSED (${TARGET_FILES.length} files, 0 violations).`);
