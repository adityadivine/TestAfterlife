# TestAfterlife

> Deleted tests still have something to say.

An open-source software archaeology and historical test resurrection laboratory that investigates the behavioural expectations software has lost, preserved, or transformed throughout its lifetime.

## The Problem

Software evolves. Tests disappear.

Some tests are deleted because they become obsolete. Others are replaced, disabled, weakened, or simply forgotten during refactoring.

But what happens to the behavioural expectations those tests once protected?

Traditional testing tools focus on the tests that exist today. TestAfterlife explores the tests that no longer exist.

## What is TestAfterlife?

TestAfterlife investigates Git history to reconstruct historical test suites, recover deleted assertions, trace test evolution, and execute historical tests against newer software revisions.

Its objective is to uncover potentially valuable regression protection that may have disappeared over time.

## Planned Features

| Feature | Description |
|---|---|
| Test Graveyard | Discover deleted, abandoned, and disabled historical tests. |
| Test Genealogy | Reconstruct test lineages across renames, relocations, splits, and consolidations. |
| Assertion Archaeology | Investigate how behavioural expectations evolved over time. |
| Assertion Strength Analysis | Identify potentially weakened or strengthened assertions. |
| Test Resurrection | Recover and execute historical tests against selected software revisions. |
| Behavioural Survival Matrix | Visualize which historical expectations survive across releases. |
| Replacement Detection | Investigate whether deleted tests were replaced by existing tests. |
| Lost Regression Protection | Identify potentially valuable behavioural expectations missing from current test suites. |
| Snapshot Archaeology | Explore historical snapshot expectations and their evolution. |
| Mutation Analysis | Investigate whether resurrected tests detect mutations missed by current tests. |
| Restoration Recommendations | Generate evidence-backed recommendations for recovering historical tests. |
| Isolated Execution | Execute historical tests within controlled container environments. |
| Local AI Assistant | Investigate historical tests using evidence-grounded AI. |
| Agentic Investigations | Conduct bounded research workflows using LangGraph. |
| Reproducible Reports | Export findings with historical provenance and experimental evidence. |

## Behavioural Survival Matrix

The following illustrative example demonstrates how historical tests could behave across different software releases.

| Historical Test | v1.0 | v2.0 | v3.0 | v4.0 |
|---|---|---|---|---|
| Session expiration | Pass | Pass | Fail | Fail |
| Invalid token rejection | Pass | Pass | Pass | Pass |
| Legacy export format | Pass | Pass | Incompatible | Incompatible |
| Payment rounding | Pass | Fail | Pass | Pass |
| Cache invalidation | Pass | Pass | Untested | Untested |

An assertion failure is an observation requiring investigation, not automatic proof of a regression.

## Research Questions

- What behavioural expectations have disappeared from a repository?
- Can deleted tests still execute against modern versions?
- Which historical assertions have become weaker?
- Were deleted tests replaced by equivalent protection?
- Can resurrected tests expose blind spots in current test suites?
- When did a historical behavioural expectation stop holding?
- Which historical tests are worth restoring?

## Planned Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| Core Engine | Python, Git, Tree-sitter, Pydantic |
| Local API | FastAPI, Server-Sent Events |
| Storage | SQLite, IndexedDB |
| Execution | Docker, Podman |
| AI Orchestration | LangChain, LangGraph |
| Local Inference | Ollama |
| Semantic Retrieval | Sentence Transformers, FAISS |
| Keyword Retrieval | SQLite FTS5 |
| Testing | pytest, Vitest, Playwright |
| CI/CD | GitHub Actions |
| Deployment | GitHub Pages |

## Engineering Principles

- Evidence before conclusions.
- Reproducibility before speculation.
- Deterministic analysis before AI interpretation.
- Historical source preservation.
- Explicit uncertainty classification.
- Isolated execution of untrusted code.
- No fabricated findings or experimental results.
- Local-first architecture.
- No mandatory paid APIs or recurring infrastructure costs.

## Development Roadmap

- [ ] Prior-art research and architecture
- [ ] Repository history and test discovery
- [ ] Historical test genealogy
- [ ] Assertion archaeology
- [ ] Test graveyard and replacement detection
- [ ] Historical test reconstruction
- [ ] Isolated execution and resurrection
- [ ] Behavioural survival analysis
- [ ] Lost regression protection analysis
- [ ] Restoration recommendations
- [ ] Storage and reproducibility
- [ ] Local API and frontend workbench
- [ ] Local AI and hybrid RAG
- [ ] LangChain and LangGraph integration
- [ ] Research benchmarks and evaluation
- [ ] Production hardening
- [ ] Comprehensive audit and release

## Project Status

Currently in the initial research and development phase.

Features, architecture, and research methodology will evolve throughout implementation. The capabilities described above represent the intended product scope, not completed functionality.

Detailed planning, architectural decisions, and implementation progress will be maintained in `PLAN.md`, `RESEARCH.md`, and `PROGRESS.md`.

## Security

Historical repository code and deleted tests are treated as untrusted inputs.

TestAfterlife is designed to use explicitly approved, resource-constrained execution environments rather than executing external repository code directly on the host.

## License

Planned release under the MIT License.

## Author

Aditya Raj

[GitHub](https://github.com/adityadivine) · [Email](mailto:aditya.swe.work@gmail.com)

---

Software remembers more than its current source code reveals.
