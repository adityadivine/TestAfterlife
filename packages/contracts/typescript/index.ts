import { z } from "zod";

export const SCHEMA_VERSION = "v1" as const;

export const EpistemicClassSchema = z.enum([
  "OBSERVED",
  "DOCUMENTED",
  "DETERMINISTIC_FINDING",
  "EXPERIMENTAL_FINDING",
  "STATIC_INFERENCE",
  "HEURISTIC_MATCH",
  "AI_INTERPRETATION",
  "HYPOTHESIS",
  "UNKNOWN",
  "INCONCLUSIVE",
]);

export const FrameworkSchema = z.enum([
  "pytest",
  "unittest",
  "jest",
  "vitest",
  "node:test",
  "unknown",
]);

export const HistoryScopeSchema = z.enum([
  "first_parent",
  "full",
  "branch",
  "tag",
  "range",
]);

export const ExecutionStatusSchema = z.enum([
  "PASS",
  "ASSERTION_FAILURE",
  "COLLECTION_FAILURE",
  "IMPORT_FAILURE",
  "FIXTURE_FAILURE",
  "SETUP_FAILURE",
  "TEARDOWN_FAILURE",
  "TARGET_API_UNAVAILABLE",
  "DEPENDENCY_FAILURE",
  "FRAMEWORK_FAILURE",
  "TIMEOUT",
  "RESOURCE_LIMIT",
  "INFRASTRUCTURE_FAILURE",
  "SKIPPED",
  "EXPECTED_FAILURE",
  "UNEXPECTED_PASS",
  "FLAKY",
  "CANCELLED",
  "NOT_EXECUTED",
  "UNKNOWN",
]);

export const AssertionStrengthClassSchema = z.enum([
  "EXACTLY_EQUIVALENT",
  "PROVABLY_WEAKER_WITHIN_SUPPORTED_DOMAIN",
  "PROVABLY_STRONGER_WITHIN_SUPPORTED_DOMAIN",
  "EXPECTATION_CHANGED",
  "ASSERTION_REMOVED",
  "ASSERTION_ADDED",
  "INCOMPARABLE",
  "HEURISTICALLY_SIMILAR",
  "UNKNOWN",
]);

export const RecommendationClassSchema = z.enum([
  "RESTORATION_CANDIDATE",
  "INVESTIGATE_BEHAVIOURAL_CHANGE",
  "POSSIBLE_REDUNDANCY",
  "LIKELY_OBSOLETE_WITH_EVIDENCE",
  "REQUIRES_ADAPTATION",
  "INSUFFICIENT_EVIDENCE",
]);

export const SourceRangeSchema = z.object({
  start_line: z.number().int().min(1),
  end_line: z.number().int().min(1),
  start_col: z.number().int().min(0).nullable().optional(),
  end_col: z.number().int().min(0).nullable().optional(),
});

export const RepositorySchema = z.object({
  schema_version: z.literal(SCHEMA_VERSION),
  id: z.string().min(1),
  name: z.string().min(1),
  source_type: z.enum(["local", "github", "remote", "synthetic"]),
  location: z.string().min(1),
  default_branch: z.string().default("main"),
  history_scope: HistoryScopeSchema.default("first_parent"),
  created_at: z.string(),
  is_synthetic: z.boolean().default(false),
});

export const AssertionSchema = z.object({
  schema_version: z.literal(SCHEMA_VERSION),
  id: z.string().min(1),
  test_version_id: z.string().min(1),
  kind: z.string().min(1),
  operator: z.string().nullable().optional(),
  expression: z.string(),
  expected_repr: z.string().nullable().optional(),
  fingerprint: z.string().min(1),
  source_range: SourceRangeSchema.nullable().optional(),
  strength_classification: AssertionStrengthClassSchema.default("UNKNOWN"),
  language: z.string().default("python"),
});

export const TestVersionSchema = z.object({
  schema_version: z.literal(SCHEMA_VERSION),
  id: z.string().min(1),
  repository_id: z.string().min(1),
  commit_sha: z.string().min(1),
  commit_timestamp: z.string().nullable().optional(),
  file_path: z.string().min(1),
  framework: FrameworkSchema.default("unknown"),
  qualified_name: z.string().min(1),
  source_range: SourceRangeSchema,
  source_digest: z.string().min(1),
  normalized_digest: z.string().min(1),
  assertion_fingerprints: z.array(z.string()).default([]),
  assertions: z.array(AssertionSchema).default([]),
  fixtures: z.array(z.string()).default([]),
  referenced_symbols: z.array(z.string()).default([]),
  parameterized: z.boolean().default(false),
  parameter_count: z.number().int().nullable().optional(),
  is_skipped: z.boolean().default(false),
  skip_reason: z.string().nullable().optional(),
  is_xfail: z.boolean().default(false),
  dynamic_unresolved: z.boolean().default(false),
  snapshot_refs: z.array(z.string()).default([]),
  source_snippet: z.string().nullable().optional(),
  provenance: z.string().default("git_ast"),
});

export const LineageEdgeSchema = z.object({
  from_version_id: z.string(),
  to_version_id: z.string(),
  relation: z.string(),
  signals: z.array(z.string()).default([]),
  epistemic_class: EpistemicClassSchema.default("DETERMINISTIC_FINDING"),
  ambiguous: z.boolean().default(false),
});

export const TestLineageSchema = z.object({
  schema_version: z.literal(SCHEMA_VERSION),
  id: z.string().min(1),
  repository_id: z.string().min(1),
  canonical_name: z.string().min(1),
  framework: FrameworkSchema.default("unknown"),
  status: z.string(),
  version_ids: z.array(z.string()).default([]),
  edges: z.array(LineageEdgeSchema).default([]),
  introduced_commit: z.string().nullable().optional(),
  last_active_commit: z.string().nullable().optional(),
  deleted_commit: z.string().nullable().optional(),
  epistemic_class: EpistemicClassSchema.default("DETERMINISTIC_FINDING"),
});

export const TestEventSchema = z.object({
  schema_version: z.literal(SCHEMA_VERSION),
  id: z.string().min(1),
  repository_id: z.string().min(1),
  event_type: z.string().min(1),
  before_revision: z.string().nullable().optional(),
  after_revision: z.string().nullable().optional(),
  before_version_id: z.string().nullable().optional(),
  after_version_id: z.string().nullable().optional(),
  lineage_id: z.string().nullable().optional(),
  detection_method: z.string(),
  uncertainty: EpistemicClassSchema.default("DETERMINISTIC_FINDING"),
  signals: z.array(z.string()).default([]),
  evidence_ids: z.array(z.string()).default([]),
  details: z.record(z.string(), z.unknown()).default({}),
});

export const EvidenceItemSchema = z.object({
  schema_version: z.literal(SCHEMA_VERSION),
  id: z.string().min(1),
  evidence_type: z.string(),
  source: z.string(),
  revision: z.string().nullable().optional(),
  source_timestamp: z.string().nullable().optional(),
  observation_timestamp: z.string(),
  content_digest: z.string(),
  epistemic_class: EpistemicClassSchema,
  related_test_ids: z.array(z.string()).default([]),
  related_experiment_ids: z.array(z.string()).default([]),
  summary: z.string(),
  storage_ref: z.string().nullable().optional(),
  redacted: z.boolean().default(false),
});

export const SurvivalObservationSchema = z.object({
  schema_version: z.literal(SCHEMA_VERSION),
  id: z.string().min(1),
  lineage_id: z.string().min(1),
  revision: z.string().min(1),
  status: ExecutionStatusSchema,
  experiment_id: z.string().nullable().optional(),
  observed_at: z.string().nullable().optional(),
  is_interpolated: z.boolean().default(false),
});

export const FindingSchema = z.object({
  schema_version: z.literal(SCHEMA_VERSION),
  id: z.string().min(1),
  repository_id: z.string().min(1),
  category: z.string(),
  title: z.string(),
  summary: z.string(),
  epistemic_class: EpistemicClassSchema,
  lineage_id: z.string().nullable().optional(),
  recommendation: RecommendationClassSchema.nullable().optional(),
  signals: z.array(z.string()).default([]),
  evidence_ids: z.array(z.string()).default([]),
});

export const InvestigationBundleSchema = z.object({
  schema_version: z.literal(SCHEMA_VERSION),
  id: z.string().min(1),
  title: z.string().min(1),
  is_synthetic: z.boolean().default(false),
  repository: RepositorySchema,
  test_versions: z.array(TestVersionSchema).default([]),
  lineages: z.array(TestLineageSchema).default([]),
  events: z.array(TestEventSchema).default([]),
  findings: z.array(FindingSchema).default([]),
  survival_observations: z.array(SurvivalObservationSchema).default([]),
  evidence: z.array(EvidenceItemSchema).default([]),
  created_at: z.string(),
});

export type EpistemicClass = z.infer<typeof EpistemicClassSchema>;
export type Framework = z.infer<typeof FrameworkSchema>;
export type ExecutionStatus = z.infer<typeof ExecutionStatusSchema>;
export type AssertionStrengthClass = z.infer<typeof AssertionStrengthClassSchema>;
export type RecommendationClass = z.infer<typeof RecommendationClassSchema>;
export type Repository = z.infer<typeof RepositorySchema>;
export type AssertionRecord = z.infer<typeof AssertionSchema>;
export type TestVersion = z.infer<typeof TestVersionSchema>;
export type TestLineage = z.infer<typeof TestLineageSchema>;
export type TestEvent = z.infer<typeof TestEventSchema>;
export type EvidenceItem = z.infer<typeof EvidenceItemSchema>;
export type SurvivalObservation = z.infer<typeof SurvivalObservationSchema>;
export type FindingRecord = z.infer<typeof FindingSchema>;
export type InvestigationBundle = z.infer<typeof InvestigationBundleSchema>;
