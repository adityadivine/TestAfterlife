# Prior-Art Research and Originality Analysis

**Research Date:** 2026-12-29  
**Product:** TestAfterlife — open-source software archaeology and historical test resurrection laboratory.  
**Tagline:** *Deleted tests still have something to say.*

## 1. Research Methodology

We conducted web and literature searches covering empirical test deletion, test suite evolution, test transplantation, assertion weakening, test amplification, mutation testing, dynamic invariant detection, repository mining, and bug benchmarks.

### Search Queries Used
- `"Understanding Test Deletion" OR "test deletion" software engineering research paper`
- `"Goalline" OR "TestDelta" OR "test transplantation" software engineering historical tests`
- `"DSpot" "EvoSuite" "Randoop" "Defects4J" "BugsInPy" "BugsJS" test evolution assertion weakening`
- `"PyDriller" "Daikon" "PIT" "Stryker" "Mutmut" software archaeology mutation testing`
- `"test suite evolution" "test repair" "test smell" "regression test selection" academic survey`
- `"SWE-bench" "git bisect" "characterization testing" "differential testing" "test suite minimization"`

## 2. Prior-Art Sources

| Work / Tool | Category | URL / Reference | Key Relevance |
|---|---|---|---|
| **Understanding Test Deletion in Java Applications** (Bhatta, Kendemah, Jha — MSR 22) | Academic paper / DELTEST dataset | https://github.com/ (via search: DELTEST, 24,431 deleted tests across 7 Java projects) | Empirical breakdown: 91.4% obsolete, 7.0% redundant, 1.6% failing; 83.2% deleted with class, 16.8% individually; deleting ~20% of redundant tests can hurt coverage or mutation scores. |
| **Understanding Myths and Realities of Test-Suite Evolution** (Pinto et al.) | Academic paper | Semantic Scholar (search index) | Shows test evolution is mostly refactoring, additions, and deletions rather than just repair. |
| **Goalline** (`goalline`) | Developer utility | Search index (`github.io`) | Checks whether historical tests from a merge base still pass against newly modified code; flags suspiciously altered/deleted tests. |
| **TestDelta** | Testing utility / research term | Search index (`github.com`, `cwi.nl`) | Fail-to-pass delta verification (base commit fails, patched commit passes) and delta-oriented SPL testing. |
| **GRAFTER / Automated Software Transplantation** (Barr et al.) | Academic research | https://earlbarr.com/ (search index) | Transplanting tests/code across donor and host programs via slicing and transformation. |
| **DSpot** | Test amplification (Java) | Search index | Amplifies existing test suites with mutation-guided assertions. |
| **EvoSuite** | Test generation (Java) | https://www.evosuite.org/ | Search-based unit test generation with regression assertions. |
| **Randoop** | Test generation (Java/C#) | Search index | Feedback-directed random test generation. |
| **Defects4J / BugsInPy / BugsJS** | Bug benchmarks | Search index (`arxiv.org`) | Curated faulty/fixed revision pairs with regression tests. |
| **PyDriller** | Repository mining (Python) | Search index | Git history traversal, commit mining, file churn extraction. |
| **Daikon** | Dynamic invariant detection | Search index | Mines likely runtime invariants from test executions. |
| **PIT (PITest)** | Mutation testing (Java) | https://pitest.org/ | Bytecode mutation testing for Java. |
| **Stryker** | Mutation testing (JS/TS/C#) | https://stryker-mutator.io/ | Mutation testing for modern JS/TS/.NET. |
| **mutmut** | Mutation testing (Python) | Search index | Mutation testing for Python/pytest. |
| **SWE-bench** | AI coding benchmark | https://www.swebench.com/ | Containerized real-repo issue resolution evaluated via native test suites. |
| **Git bisect** | VCS utility | Built into Git | Binary search over commit history for regression localization. |

## 3. Competitor and Overlap Matrix

| Capability | PyDriller | Goalline | TestDelta | DSpot / EvoSuite | PIT / Stryker / mutmut | Defects4J / BugsInPy | **TestAfterlife** |
|---|---|---|---|---|---|---|---|
| Git history mining | Yes | Merge-base only | Base/head only | No | No | Static curated snapshots | Yes (bounded, merge-aware) |
| Test genealogy (renames/splits/merges) | No | No | No | No | No | No | Yes (deterministic + uncertainty) |
| Assertion strength archaeology | No | No | No | Amplification | Indirect (mutants) | No | Yes (conservative predicate classes) |
| Deleted test graveyard & context | No | Flags PR diff | No | No | No | No | Yes (with documentary vs inferred split) |
| Replacement candidate detection | No | No | No | No | No | No | Yes (multi-signal, no false equivalence) |
| Historical test resurrection | No | Base → head | Base → head | No | No | Fixed replay | Yes (exact / mechanical / approved assisted) |
| Behavioural survival matrix | No | No | No | No | No | No | Yes (sampled revisions, untested explicit) |
| Isolated container execution | No | Optional | Optional | No | Local | Containerized | Yes (fail-closed, approval-gated) |
| Lost regression protection analysis | No | No | No | No | Current suite only | No | Yes (coverage + optional mutation delta) |
| Evidence-grounded local AI | No | No | No | No | No | No | Optional (after deterministic core) |

## 4. Originality Assessment and Limitations

We do **not** claim TestAfterlife is the "world's first" tool for test deletion analysis, test transplantation, or historical test replay. Substantial prior art exists for each individual building block:
- Empirical test deletion mining exists (e.g., DELTEST).
- Base-to-head old-test replay exists (e.g., Goalline, TestDelta).
- Cross-version/clone test transplantation exists (e.g., GRAFTER).
- Repository mining (PyDriller), mutation testing (PIT, Stryker, mutmut), and invariant inference (Daikon) are mature.

**Unresolved originality questions:**
- Whether multi-language (Python + JS/TS) deterministic lineage graphs with conservative assertion-implication reasoning materially reduce false deletion alerts compared to heuristic git-rename tracking on real-world repositories.
- Exact overlap with emerging closed-source CI tools and recent 2025–2026 LLM test-repair tools, which were not exhaustively surveyed.

## 5. Proposed Differentiation

TestAfterlife integrates these distinct capabilities into a single, local-first, reproducible **historical behavioural research laboratory** centered on the **historical test lineage** abstraction:
1. Deterministic multi-signal test genealogy (renames, relocations, splits, consolidations, migrations, ambiguity preserved).
2. Conservative assertion archaeology with formal/deterministic predicate classification within supported domains.
3. Documentary-vs-inferred deletion context and replacement candidate analysis without inventing maintainer intent.
4. Approval-gated, fail-closed containerized test resurrection with exact, mechanical, and assisted adaptation modes.
5. Behavioural survival matrices that never interpolate untested revisions and distinguish infrastructure failures from assertion failures.
6. Evidence-backed restoration recommendations and patch exports (never auto-modifying external repositories).
7. Optional local-only AI investigation layer built strictly on top of verified deterministic evidence.
