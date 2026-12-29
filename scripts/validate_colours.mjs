/**
 * Automated Colour Validation Script for TestAfterlife.
 * Enforces HSL saturation limits by category, universal neon detection,
 * forbidden hex codes, and prohibition of gradients/glows/glassmorphism.
 */
import fs from "node:fs";
import path from "node:path";

const TARGET_FILES = [
  "apps/web/src/styles/global.css",
  "apps/web/public/favicon.svg",
  "apps/web/src/components/BrandMark.tsx",
];

const FORBIDDEN_HEX = new Set([
  "#39ff14",
  "#00ff00",
  "#00ffff",
  "#00ffcc",
  "#00bfff",
  "#0000ff",
  "#bf00ff",
  "#7c3aed",
  "#6366f1",
  "#ff69b4",
  "#ff10f0",
  "#ff00ff",
  "#ffff00",
  "#ff6600",
  "#ff0000",
]);

const FORBIDDEN_EFFECTS = [
  /linear-gradient\s*\(/i,
  /radial-gradient\s*\(/i,
  /conic-gradient\s*\(/i,
  /repeating-linear-gradient\s*\(/i,
  /repeating-radial-gradient\s*\(/i,
  /repeating-conic-gradient\s*\(/i,
  /<linearGradient\b/i,
  /<radialGradient\b/i,
  /backdrop-filter\s*:/i,
  /text-shadow\s*:/i,
];

function hexToRgb(hex) {
  const clean = hex.replace("#", "");
  const full =
    clean.length === 3
      ? clean
          .split("")
          .map((c) => c + c)
          .join("")
      : clean.slice(0, 6);
  const num = parseInt(full, 16);
  return [(num >> 16) & 255, (num >> 8) & 255, num & 255];
}

function rgbToHsl(r, g, b) {
  const rn = r / 255;
  const gn = g / 255;
  const bn = b / 255;
  const max = Math.max(rn, gn, bn);
  const min = Math.min(rn, gn, bn);
  const l = (max + min) / 2;
  let s = 0;
  if (max !== min) {
    const d = max - min;
    s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
  }
  return { s: s * 100, l: l * 100 };
}

function rgbToHsv(r, g, b) {
  const rn = r / 255;
  const gn = g / 255;
  const bn = b / 255;
  const max = Math.max(rn, gn, bn);
  const min = Math.min(rn, gn, bn);
  const d = max - min;
  const s = max === 0 ? 0 : d / max;
  return { s: s * 100, v: max * 100 };
}

function checkNeon(r, g, b) {
  const hsl = rgbToHsl(r, g, b);
  const hsv = rgbToHsv(r, g, b);
  if (hsl.s >= 80) return `HSL saturation ${hsl.s.toFixed(1)}% >= 80%`;
  if (hsl.s >= 65 && hsl.l >= 40 && hsl.l <= 75) {
    return `HSL saturation ${hsl.s.toFixed(1)}% >= 65% with lightness ${hsl.l.toFixed(1)}% in [40%,75%]`;
  }
  if (hsv.s >= 70 && hsv.v >= 85) {
    return `HSV saturation ${hsv.s.toFixed(1)}% >= 70% with brightness ${hsv.v.toFixed(1)}% >= 85%`;
  }
  return null;
}

function categoryLimitForVar(name) {
  const n = name.toLowerCase();
  if (n === "--bg" || n === "--surface-code") return 8;
  if (n === "--nav-bg" || n === "--surface" || n === "--surface-elevated") return 10;
  if (n.includes("border")) return 12;
  if (n === "--text" || n === "--accent-fg") return 12;
  if (n === "--text-secondary" || n === "--muted") return 15;
  if (n.includes("-bg")) return 20;
  if (n === "--accent" || n === "--accent-hover") return 55;
  if (n.includes("-fg")) return 65;
  return 65;
}

const violations = [];

for (const rel of TARGET_FILES) {
  const fullPath = path.resolve(rel);
  if (!fs.existsSync(fullPath)) continue;
  const lines = fs.readFileSync(fullPath, "utf8").split(/\r?\n/);

  lines.forEach((line, idx) => {
    const lineNo = idx + 1;
    for (const rx of FORBIDDEN_EFFECTS) {
      if (rx.test(line)) {
        violations.push(`${rel}:${lineNo}: prohibited CSS/SVG effect matching ${rx}`);
      }
    }

    const varMatch = line.match(/^\s*(--[a-z0-9-]+)\s*:\s*([^;]+);/i);
    const hexMatches = line.match(/#[0-9a-fA-F]{3,6}\b/g) || [];
    for (const hex of hexMatches) {
      const lower = hex.toLowerCase();
      if (FORBIDDEN_HEX.has(lower)) {
        violations.push(`${rel}:${lineNo}: explicitly forbidden hex colour ${hex}`);
      }
      const [r, g, b] = hexToRgb(lower);
      const neonReason = checkNeon(r, g, b);
      if (neonReason) {
        violations.push(`${rel}:${lineNo}: neon colour ${hex} (${neonReason})`);
      }
      if (varMatch) {
        const limit = categoryLimitForVar(varMatch[1]);
        const { s } = rgbToHsl(r, g, b);
        if (s > limit) {
          violations.push(
            `${rel}:${lineNo}: ${varMatch[1]} (${hex}) saturation ${s.toFixed(1)}% exceeds ${limit}% limit`,
          );
        }
      }
    }
  });
}

if (violations.length > 0) {
  console.error("Colour validation FAILED:");
  for (const v of violations) console.error(`  - ${v}`);
  process.exit(1);
}

console.log(`Colour validation PASSED (${TARGET_FILES.length} files checked, 0 violations).`);
