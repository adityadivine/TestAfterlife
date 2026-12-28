# Test Discovery Algorithm

## Supported Initial Frameworks
- **Python:** `pytest`, `unittest` (functions, test classes, `pytest.mark.parametrize`, fixtures, `skip`/`skipif`/`xfail`).
- **JavaScript / TypeScript:** `Jest`, `Vitest`, Node.js built-in `node:test` (`describe`, `test`, `it`, `.each`, `.skip`, `.todo`, snapshots, async tests).

## Approach
1. Detect candidate frameworks from repo config files (`pyproject.toml`, `pytest.ini`, `package.json`, `vitest.config.*`, `jest.config.*`) and file-level AST imports.
2. Parse each test file statically using syntax-aware parsers (`ast` for Python; Tree-sitter or structured parser for JS/TS). Never rely solely on regex or filenames.
3. Cache parsed results by `(content_digest, parser_version)`.
4. Emit `TestVersion` records distinguishing logical test identity, historical version, parameterized test template vs runtime instances, and skip/xfail markers.
5. Explicitly flag dynamically generated tests (e.g., `for` loops registering tests dynamically, computed names) as `DYNAMIC_UNRESOLVED` rather than dropping or guessing them.
