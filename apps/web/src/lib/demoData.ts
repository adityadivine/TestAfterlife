export type SurvivalCellStatus =
  | "PASS"
  | "ASSERTION_FAILURE"
  | "TARGET_API_UNAVAILABLE"
  | "FIXTURE_FAILURE"
  | "NOT_EXECUTED"
  | "SKIPPED";

export interface DemoGraveyardItem {
  id: string;
  name: string;
  path: string;
  framework: string;
  introducedCommit: string;
  deletedCommit: string;
  category: string;
  evidenceClass: "DOCUMENTED" | "UNKNOWN";
  replacementStatus: string;
  assertions: string[];
  commitSubject: string;
}

export interface DemoLineageEdge {
  from: string;
  to: string;
  relation: string;
  ambiguous: boolean;
  signals: string[];
}

export interface DemoLineage {
  id: string;
  name: string;
  status: "deleted" | "active" | "disabled" | "ambiguous";
  versions: string[];
  edges: DemoLineageEdge[];
}

export interface DemoAssertionDiff {
  id: string;
  testName: string;
  revisionRange: string;
  before: string;
  after: string;
  classification: string;
  domain: string;
  rationale: string;
}

export interface DemoSurvivalRow {
  lineageId: string;
  testName: string;
  cells: Record<string, SurvivalCellStatus>;
}

export interface DemoInvestigation {
  id: string;
  title: string;
  isSynthetic: boolean;
  repository: {
    name: string;
    scope: string;
    frameworks: string[];
    commitsScanned: number;
    defaultBranch: string;
  };
  revisions: string[];
  graveyard: DemoGraveyardItem[];
  lineages: DemoLineage[];
  assertions: DemoAssertionDiff[];
  survivalRows: DemoSurvivalRow[];
  limitations: string[];
}

export const SYNTHETIC_DEMO: DemoInvestigation = {
  id: "inv-synthetic-billing-001",
  title: "Synthetic Billing Service Archaeology (Demo)",
  isSynthetic: true,
  repository: {
    name: "synthetic/billing-service",
    scope: "first_parent (main)",
    frameworks: ["pytest", "vitest"],
    commitsScanned: 42,
    defaultBranch: "main",
  },
  revisions: ["v1.0", "v2.0", "v3.0", "v4.0"],
  graveyard: [
    {
      id: "lin-session-exp",
      name: "tests/test_auth.py::test_session_expiration",
      path: "tests/test_auth.py",
      framework: "pytest",
      introducedCommit: "a10c4f1",
      deletedCommit: "d4b92e0",
      category: "DOCUMENTED_UNCATEGORIZED",
      evidenceClass: "DOCUMENTED",
      replacementStatus: "NO_CANDIDATE_FOUND",
      assertions: ["assert response.status_code == 401", "assert 'expired' in response.json()['error']"],
      commitSubject: "chore: cleanup tests",
    },
    {
      id: "lin-legacy-export",
      name: "tests/test_export.py::test_legacy_csv_format",
      path: "tests/test_export.py",
      framework: "pytest",
      introducedCommit: "b21d9a4",
      deletedCommit: "f03e11c",
      category: "FEATURE_REMOVED",
      evidenceClass: "DOCUMENTED",
      replacementStatus: "NO_CANDIDATE_FOUND",
      assertions: ["assert export_csv_v1(rows).startswith('id,total')"],
      commitSubject: "feat: drop legacy v1 CSV export feature",
    },
    {
      id: "lin-payment-round",
      name: "tests/test_rounding.py::test_half_even_rounding",
      path: "tests/test_rounding.py",
      framework: "pytest",
      introducedCommit: "c77a012",
      deletedCommit: "e91a5d8",
      category: "TEST_FLAKY",
      evidenceClass: "DOCUMENTED",
      replacementStatus: "PARTIAL_REPLACEMENT_CANDIDATE",
      assertions: ["assert round_currency(1.005) == Decimal('1.00')"],
      commitSubject: "test: remove flaky currency rounding check",
    },
    {
      id: "lin-cache-fixture",
      name: "src/cache.test.ts::invalidates stale entry",
      path: "src/cache.test.ts",
      framework: "vitest",
      introducedCommit: "11f8a22",
      deletedCommit: "88c2b10",
      category: "UNKNOWN_REASON",
      evidenceClass: "UNKNOWN",
      replacementStatus: "NO_CANDIDATE_FOUND",
      assertions: ["expect(cache.get('k')).toBeUndefined()"],
      commitSubject: "",
    },
  ],
  lineages: [
    {
      id: "lin-session-exp",
      name: "test_session_expiration",
      status: "deleted",
      versions: ["v1.0:test_session_exp", "v2.0:test_session_expiration", "v3.0:DELETED"],
      edges: [
        {
          from: "v1.0:test_session_exp",
          to: "v2.0:test_session_expiration",
          relation: "TEST_RENAMED",
          ambiguous: false,
          signals: ["normalized_digest"],
        },
      ],
    },
    {
      id: "lin-payment-round",
      name: "test_half_even_rounding",
      status: "ambiguous",
      versions: ["v1.0:test_rounding", "v2.0:test_rounding_a", "v2.0:test_rounding_b"],
      edges: [
        {
          from: "v1.0:test_rounding",
          to: "v2.0:test_rounding_a",
          relation: "split_candidate",
          ambiguous: true,
          signals: ["assertion_symbol_overlap"],
        },
        {
          from: "v1.0:test_rounding",
          to: "v2.0:test_rounding_b",
          relation: "split_candidate",
          ambiguous: true,
          signals: ["assertion_symbol_overlap"],
        },
      ],
    },
  ],
  assertions: [
    {
      id: "ad-1",
      testName: "tests/test_api.py::test_create_invoice",
      revisionRange: "v2.0 → v3.0",
      before: "response.status_code == 201",
      after: "response.status_code < 400",
      classification: "PROVABLY_WEAKER_WITHIN_SUPPORTED_DOMAIN",
      domain: "numeric_interval",
      rationale: "Later interval accepts strictly more status codes than exact equality 201.",
    },
    {
      id: "ad-2",
      testName: "tests/test_errors.py::test_missing_account",
      revisionRange: "v2.0 → v3.0",
      before: "pytest.raises(KeyError)",
      after: "pytest.raises(LookupError)",
      classification: "PROVABLY_WEAKER_WITHIN_SUPPORTED_DOMAIN",
      domain: "exception_hierarchy",
      rationale: "Expected exception broadened from KeyError to supertype LookupError.",
    },
    {
      id: "ad-3",
      testName: "src/price.test.ts::checks strict zero",
      revisionRange: "v3.0 → v4.0",
      before: "total === 0",
      after: "total == 0",
      classification: "INCOMPARABLE",
      domain: "js_equality_semantics",
      rationale: "JavaScript loose (==) and strict (===) equality differ semantically.",
    },
  ],
  survivalRows: [
    {
      lineageId: "lin-session-exp",
      testName: "Session expiration",
      cells: {
        "v1.0": "PASS",
        "v2.0": "PASS",
        "v3.0": "ASSERTION_FAILURE",
        "v4.0": "ASSERTION_FAILURE",
      },
    },
    {
      lineageId: "lin-invalid-token",
      testName: "Invalid token rejection",
      cells: {
        "v1.0": "PASS",
        "v2.0": "PASS",
        "v3.0": "PASS",
        "v4.0": "PASS",
      },
    },
    {
      lineageId: "lin-legacy-export",
      testName: "Legacy export format",
      cells: {
        "v1.0": "PASS",
        "v2.0": "PASS",
        "v3.0": "TARGET_API_UNAVAILABLE",
        "v4.0": "TARGET_API_UNAVAILABLE",
      },
    },
    {
      lineageId: "lin-payment-round",
      testName: "Payment rounding",
      cells: {
        "v1.0": "PASS",
        "v2.0": "ASSERTION_FAILURE",
        "v3.0": "PASS",
        "v4.0": "PASS",
      },
    },
    {
      lineageId: "lin-cache-fixture",
      testName: "Old cache fixture",
      cells: {
        "v1.0": "PASS",
        "v2.0": "NOT_EXECUTED",
        "v3.0": "FIXTURE_FAILURE",
        "v4.0": "NOT_EXECUTED",
      },
    },
  ],
  limitations: [
    "This dataset is synthetic and clearly labeled for Static Mode demonstration.",
    "No real repository code is executed in Static Mode (GitHub Pages).",
    "Untested survival matrix cells remain NOT_EXECUTED and are never interpolated.",
    "Generic commit messages such as 'cleanup tests' do not establish redundancy.",
  ],
};
