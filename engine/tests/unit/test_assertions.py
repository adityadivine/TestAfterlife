"""Unit tests for conservative assertion strength classification."""

from testafterlife.assertions.analyzer import compare_assertions
from testafterlife.contracts.enums import AssertionStrengthClass
from testafterlife.contracts.models import AssertionRecord


def _a(expr: str, lang: str = "python") -> AssertionRecord:
    return AssertionRecord(
        id=f"a-{hash(expr)}",
        test_version_id="tv-1",
        kind="assert",
        expression=expr,
        fingerprint=f"fp-{hash(expr)}",
        language=lang,
    )


def test_numeric_interval_weakening_and_strengthening() -> None:
    weaker = compare_assertions(_a("response.status_code == 201"), _a("response.status_code < 400"))
    assert weaker.classification == AssertionStrengthClass.PROVABLY_WEAKER_WITHIN_SUPPORTED_DOMAIN

    stronger = compare_assertions(
        _a("response.status_code < 400"), _a("response.status_code == 201")
    )
    assert (
        stronger.classification == AssertionStrengthClass.PROVABLY_STRONGER_WITHIN_SUPPORTED_DOMAIN
    )

    changed = compare_assertions(
        _a("response.status_code == 500"), _a("response.status_code < 400")
    )
    assert changed.classification == AssertionStrengthClass.EXPECTATION_CHANGED


def test_collection_length_and_string_containment() -> None:
    len_weak = compare_assertions(_a("len(items) == 3"), _a("len(items) >= 1"))
    assert (
        len_weak.classification == AssertionStrengthClass.PROVABLY_WEAKER_WITHIN_SUPPORTED_DOMAIN
    )

    str_weak = compare_assertions(_a("msg == 'invalid token'"), _a("'invalid' in msg"))
    assert (
        str_weak.classification == AssertionStrengthClass.PROVABLY_WEAKER_WITHIN_SUPPORTED_DOMAIN
    )


def test_exception_hierarchy() -> None:
    broadened = compare_assertions(_a("pytest.raises(KeyError)"), _a("pytest.raises(LookupError)"))
    assert (
        broadened.classification == AssertionStrengthClass.PROVABLY_WEAKER_WITHIN_SUPPORTED_DOMAIN
    )
    narrowed = compare_assertions(_a("pytest.raises(Exception)"), _a("pytest.raises(ValueError)"))
    assert (
        narrowed.classification == AssertionStrengthClass.PROVABLY_STRONGER_WITHIN_SUPPORTED_DOMAIN
    )


def test_js_loose_vs_strict_is_incomparable() -> None:
    res = compare_assertions(_a("a === 1", "javascript"), _a("a == 1", "javascript"))
    assert res.classification == AssertionStrengthClass.INCOMPARABLE


def test_removed_added_and_unknown() -> None:
    assert (
        compare_assertions(_a("x == 1"), None).classification
        == AssertionStrengthClass.ASSERTION_REMOVED
    )
    assert (
        compare_assertions(None, _a("x == 1")).classification
        == AssertionStrengthClass.ASSERTION_ADDED
    )
    assert (
        compare_assertions(_a("custom_pred(a)"), _a("other_pred(a)")).classification
        == AssertionStrengthClass.UNKNOWN
    )


def test_nan_and_approx_float_assertions_are_incomparable() -> None:
    nan_cmp = compare_assertions(_a("x == float('nan')"), _a("x < 400"))
    assert nan_cmp.classification == AssertionStrengthClass.INCOMPARABLE
    approx_cmp = compare_assertions(_a("x == pytest.approx(1.0, abs=1e-3)"), _a("x == 1.0"))
    assert approx_cmp.classification == AssertionStrengthClass.INCOMPARABLE
