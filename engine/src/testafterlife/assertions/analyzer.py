"""Conservative assertion archaeology and predicate strength classification."""

from __future__ import annotations

import re

from pydantic import BaseModel

from testafterlife.contracts.enums import AssertionStrengthClass, EpistemicClass
from testafterlife.contracts.models import AssertionRecord

_NUM_CMP_RE = re.compile(
    r"^(?P<lhs>.+?)\s*(?P<op>==|!=|<=|>=|<|>)\s*(?P<rhs>-?\d+(?:\.\d+)?)$"
)
_LEN_CMP_RE = re.compile(
    r"^len\((?P<target>.+?)\)\s*(?P<op>==|!=|<=|>=|<|>)\s*(?P<rhs>\d+)$"
)
_STR_EQ_RE = re.compile(r"^(?P<lhs>.+?)\s*==\s*(?P<q>['\"])(?P<val>[^'\"]+)(?P=q)$")
_STR_IN_RE = re.compile(r"^(?P<q>['\"])(?P<val>[^'\"]+)(?P=q)\s+in\s+(?P<lhs>.+?)$")
_PY_RAISES_RE = re.compile(r"raises\(\s*(?P<exc>[A-Za-z_][A-Za-z0-9_.]*)")

# Conservative subset of built-in Python exception hierarchy (child -> parents).
_EXCEPTION_PARENTS: dict[str, str] = {
    "KeyError": "LookupError",
    "IndexError": "LookupError",
    "LookupError": "Exception",
    "ValueError": "Exception",
    "TypeError": "Exception",
    "ZeroDivisionError": "ArithmeticError",
    "OverflowError": "ArithmeticError",
    "ArithmeticError": "Exception",
    "FileNotFoundError": "OSError",
    "PermissionError": "OSError",
    "OSError": "Exception",
    "RuntimeError": "Exception",
    "AssertionError": "Exception",
}


class AssertionComparison(BaseModel):
    before_expression: str | None
    after_expression: str | None
    classification: AssertionStrengthClass
    epistemic_class: EpistemicClass
    rationale: str
    domain: str = "unknown"


def _is_exception_subclass(child: str, parent: str) -> bool:
    cur = child
    seen: set[str] = set()
    while cur in _EXCEPTION_PARENTS and cur not in seen:
        seen.add(cur)
        cur = _EXCEPTION_PARENTS[cur]
        if cur == parent:
            return True
    return False


def _compare_numeric_interval(
    lhs_op: str,
    lhs_val: float,
    rhs_op: str,
    rhs_val: float,
) -> AssertionStrengthClass | None:
    """Return classification of changing (lhs_op lhs_val) -> (rhs_op rhs_val)."""
    if lhs_op == "==" and rhs_op in {"<", "<=", ">", ">="}:
        holds = (
            (rhs_op == "<" and lhs_val < rhs_val)
            or (rhs_op == "<=" and lhs_val <= rhs_val)
            or (rhs_op == ">" and lhs_val > rhs_val)
            or (rhs_op == ">=" and lhs_val >= rhs_val)
        )
        return (
            AssertionStrengthClass.PROVABLY_WEAKER_WITHIN_SUPPORTED_DOMAIN
            if holds
            else AssertionStrengthClass.EXPECTATION_CHANGED
        )
    if rhs_op == "==" and lhs_op in {"<", "<=", ">", ">="}:
        holds = (
            (lhs_op == "<" and rhs_val < lhs_val)
            or (lhs_op == "<=" and rhs_val <= lhs_val)
            or (lhs_op == ">" and rhs_val > lhs_val)
            or (lhs_op == ">=" and rhs_val >= lhs_val)
        )
        return (
            AssertionStrengthClass.PROVABLY_STRONGER_WITHIN_SUPPORTED_DOMAIN
            if holds
            else AssertionStrengthClass.EXPECTATION_CHANGED
        )
    if lhs_op == ">" and rhs_op == ">=" and lhs_val >= rhs_val:
        return AssertionStrengthClass.PROVABLY_WEAKER_WITHIN_SUPPORTED_DOMAIN
    if lhs_op == "<" and rhs_op == "<=" and lhs_val <= rhs_val:
        return AssertionStrengthClass.PROVABLY_WEAKER_WITHIN_SUPPORTED_DOMAIN
    if lhs_op == ">=" and rhs_op == ">=":
        if rhs_val < lhs_val:
            return AssertionStrengthClass.PROVABLY_WEAKER_WITHIN_SUPPORTED_DOMAIN
        if rhs_val > lhs_val:
            return AssertionStrengthClass.PROVABLY_STRONGER_WITHIN_SUPPORTED_DOMAIN
    if lhs_op == "<=" and rhs_op == "<=":
        if rhs_val > lhs_val:
            return AssertionStrengthClass.PROVABLY_WEAKER_WITHIN_SUPPORTED_DOMAIN
        if rhs_val < lhs_val:
            return AssertionStrengthClass.PROVABLY_STRONGER_WITHIN_SUPPORTED_DOMAIN
    return None


def compare_assertions(
    before: AssertionRecord | None,
    after: AssertionRecord | None,
) -> AssertionComparison:
    """Conservatively compare two assertions within supported deterministic domains."""
    if before is not None and after is None:
        return AssertionComparison(
            before_expression=before.expression,
            after_expression=None,
            classification=AssertionStrengthClass.ASSERTION_REMOVED,
            epistemic_class=EpistemicClass.DETERMINISTIC_FINDING,
            rationale="Historical assertion is absent in the later version.",
            domain="structural",
        )
    if before is None and after is not None:
        return AssertionComparison(
            before_expression=None,
            after_expression=after.expression,
            classification=AssertionStrengthClass.ASSERTION_ADDED,
            epistemic_class=EpistemicClass.DETERMINISTIC_FINDING,
            rationale="New assertion introduced in the later version.",
            domain="structural",
        )
    assert before is not None and after is not None

    b_expr = before.expression.strip()
    a_expr = after.expression.strip()

    # Conservative guard: NaN / math.isnan / floating-point approx tolerances are never
    # treated as simple ordered numeric intervals.
    lower_b = b_expr.lower()
    lower_a = a_expr.lower()
    if any(tok in lower_b or tok in lower_a for tok in ("nan", "isclose", "pytest.approx")):
        return AssertionComparison(
            before_expression=b_expr,
            after_expression=a_expr,
            classification=AssertionStrengthClass.INCOMPARABLE,
            epistemic_class=EpistemicClass.DETERMINISTIC_FINDING,
            rationale=(
                "NaN and floating-point approximate tolerance assertions are excluded from "
                "ordered interval implication."
            ),
            domain="floating_point_semantics",
        )

    # Exact textual equivalence within the same language.
    if before.language == after.language and re.sub(r"\s+", " ", b_expr) == re.sub(
        r"\s+", " ", a_expr
    ):
        return AssertionComparison(
            before_expression=b_expr,
            after_expression=a_expr,
            classification=AssertionStrengthClass.EXACTLY_EQUIVALENT,
            epistemic_class=EpistemicClass.DETERMINISTIC_FINDING,
            rationale="Normalized assertion expressions are identical.",
            domain="syntactic",
        )

    # JavaScript loose vs strict equality must never be equated.
    if (before.language == "javascript" or after.language == "javascript") and (
        ("===" in b_expr and "==" in a_expr and "===" not in a_expr)
        or ("===" in a_expr and "==" in b_expr and "===" not in b_expr)
    ):
        return AssertionComparison(
            before_expression=b_expr,
            after_expression=a_expr,
            classification=AssertionStrengthClass.INCOMPARABLE,
            epistemic_class=EpistemicClass.DETERMINISTIC_FINDING,
            rationale="JavaScript loose (==) and strict (===) equality differ semantically.",
            domain="js_equality_semantics",
        )

    # Collection length comparison: len(xs) == 3 -> len(xs) >= 1.
    b_len = _LEN_CMP_RE.match(b_expr)
    a_len = _LEN_CMP_RE.match(a_expr)
    if b_len and a_len and b_len.group("target").strip() == a_len.group("target").strip():
        cls = _compare_numeric_interval(
            b_len.group("op"),
            float(b_len.group("rhs")),
            a_len.group("op"),
            float(a_len.group("rhs")),
        )
        if cls is not None:
            return AssertionComparison(
                before_expression=b_expr,
                after_expression=a_expr,
                classification=cls,
                epistemic_class=EpistemicClass.DETERMINISTIC_FINDING,
                rationale="Compared collection length predicates over non-negative integers.",
                domain="collection_length",
            )

    # Numeric comparison: x == 201 -> x < 400.
    b_num = _NUM_CMP_RE.match(b_expr)
    a_num = _NUM_CMP_RE.match(a_expr)
    if b_num and a_num and b_num.group("lhs").strip() == a_num.group("lhs").strip():
        cls = _compare_numeric_interval(
            b_num.group("op"),
            float(b_num.group("rhs")),
            a_num.group("op"),
            float(a_num.group("rhs")),
        )
        if cls is not None:
            return AssertionComparison(
                before_expression=b_expr,
                after_expression=a_expr,
                classification=cls,
                epistemic_class=EpistemicClass.DETERMINISTIC_FINDING,
                rationale="Compared numeric interval predicates on identical target expression.",
                domain="numeric_interval",
            )

    # Exact string equality vs substring containment.
    b_seq = _STR_EQ_RE.match(b_expr)
    a_sin = _STR_IN_RE.match(a_expr)
    if (
        b_seq
        and a_sin
        and b_seq.group("lhs").strip() == a_sin.group("lhs").strip()
        and a_sin.group("val") in b_seq.group("val")
    ):
        return AssertionComparison(
            before_expression=b_expr,
            after_expression=a_expr,
            classification=AssertionStrengthClass.PROVABLY_WEAKER_WITHIN_SUPPORTED_DOMAIN,
            epistemic_class=EpistemicClass.DETERMINISTIC_FINDING,
            rationale="Substring containment accepts strictly more strings than exact equality.",
            domain="string_containment",
        )

    a_seq = _STR_EQ_RE.match(a_expr)
    b_sin = _STR_IN_RE.match(b_expr)
    if (
        a_seq
        and b_sin
        and a_seq.group("lhs").strip() == b_sin.group("lhs").strip()
        and b_sin.group("val") in a_seq.group("val")
    ):
        return AssertionComparison(
            before_expression=b_expr,
            after_expression=a_expr,
            classification=AssertionStrengthClass.PROVABLY_STRONGER_WITHIN_SUPPORTED_DOMAIN,
            epistemic_class=EpistemicClass.DETERMINISTIC_FINDING,
            rationale="Exact string equality is stricter than substring containment.",
            domain="string_containment",
        )

    # Exception hierarchy (pytest.raises).
    b_exc = _PY_RAISES_RE.search(b_expr)
    a_exc = _PY_RAISES_RE.search(a_expr)
    if b_exc and a_exc:
        bc, ac = b_exc.group("exc"), a_exc.group("exc")
        if _is_exception_subclass(bc, ac):
            return AssertionComparison(
                before_expression=b_expr,
                after_expression=a_expr,
                classification=AssertionStrengthClass.PROVABLY_WEAKER_WITHIN_SUPPORTED_DOMAIN,
                epistemic_class=EpistemicClass.DETERMINISTIC_FINDING,
                rationale=f"Expected exception broadened from {bc} to supertype {ac}.",
                domain="exception_hierarchy",
            )
        if _is_exception_subclass(ac, bc):
            return AssertionComparison(
                before_expression=b_expr,
                after_expression=a_expr,
                classification=AssertionStrengthClass.PROVABLY_STRONGER_WITHIN_SUPPORTED_DOMAIN,
                epistemic_class=EpistemicClass.DETERMINISTIC_FINDING,
                rationale=f"Expected exception narrowed from {bc} to subtype {ac}.",
                domain="exception_hierarchy",
            )

    return AssertionComparison(
        before_expression=b_expr,
        after_expression=a_expr,
        classification=AssertionStrengthClass.UNKNOWN,
        epistemic_class=EpistemicClass.UNKNOWN,
        rationale="Assertions lie outside supported deterministic implication domains.",
        domain="unsupported",
    )
