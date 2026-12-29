# Remediation Plan (M25 → M26)

## M26 Remediation Scope (Actionable Immediate Fixes)
1. **Cross-runtime contract parity test (SEC-001):** Add a pytest test in `engine/tests/unit/test_contracts_and_cli.py` validating `packages/contracts/examples/repository-v1.json` identically in Pydantic v2.
2. **Silence `PytestCollectionWarning` on `TestEventType`:** Add `__test__ = False` on `TestEventType` in `engine/src/testafterlife/contracts/enums.py`.
3. **Final `PROGRESS.md` checkpoint:** Record exact final state across M00–M26.

## Post-Alpha Roadmap (Clearly Disclosed)
- Expand CLI subcommands (`scan`, `graveyard`, `serve`) wrapping existing engine modules.
- Wire Connected-mode API client in `apps/web/` to loopback FastAPI server.
- Add optional `[ai]` adapters for `SentenceTransformers`, `FAISS`, `langchain-core`, and `langgraph`.
- Add Playwright multi-viewport visual & a11y verification and ESLint flat config.
- Upgrade JS/TS test discovery to Tree-sitter grammar bindings.
- Run live container isolation smoke test with an explicitly approved pinned Python image.
