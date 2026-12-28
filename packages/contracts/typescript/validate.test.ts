import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { RepositorySchema } from "./index.js";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const examplePath = path.resolve(__dirname, "../examples/repository-v1.json");

test("validates canonical repository-v1 example", () => {
  const raw = JSON.parse(fs.readFileSync(examplePath, "utf8"));
  const parsed = RepositorySchema.parse(raw);
  assert.equal(parsed.id, "repo-synthetic-001");
  assert.equal(parsed.is_synthetic, true);
});
