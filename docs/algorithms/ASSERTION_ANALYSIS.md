# Assertion Archaeology & Strength Analysis

## Extraction
Extract assertions independently of test names across supported Python and JS/TS forms: equality, inequality, boolean checks, exception/rejection expectations, membership, collection length, type checks, numeric comparisons, approximate equality, string matching, snapshots, and mock interactions.

## Conservative Strength Classifications
- `EXACTLY_EQUIVALENT`
- `PROVABLY_WEAKER_WITHIN_SUPPORTED_DOMAIN`
- `PROVABLY_STRONGER_WITHIN_SUPPORTED_DOMAIN`
- `EXPECTATION_CHANGED`
- `ASSERTION_REMOVED`
- `ASSERTION_ADDED`
- `INCOMPARABLE`
- `HEURISTICALLY_SIMILAR`
- `UNKNOWN`

## Supported Deterministic Predicate Domains
1. **Numeric constraints:** e.g., `x == 201` ⇒ `x < 400` (stricter → weaker within numeric domain).
2. **Collection length:** e.g., `len(xs) == 3` ⇒ `len(xs) >= 1` (stricter → weaker).
3. **String equality vs containment:** `s == "abc"` ⇒ `"ab" in s` (only when compatible semantics hold).
4. **Exception hierarchy:** known built-in subtype → supertype (e.g., `KeyError` → `LookupError` → `Exception`).
5. **Language semantics:** JS loose equality (`==`) and strict equality (`===`) are **never** treated as equivalent.

Arbitrary assertion implication is undecidable; unsupported cases return `INCOMPARABLE` or `UNKNOWN`. A weaker assertion may represent an intentional requirement change and is reported with evidence rather than judgment.
