---
name: test-audit
description: Audit tests in a diff, directory, or suite using the two-edit behavior test; clean accepted findings and optionally enforce an accepted policy with strict or ratchet rollout.
disable-model-invocation: true
---

# Test Audit

A test earns its place only when it **fails if observable behavior breaks** and **passes if internal implementation changes**. Everything else is dead weight or refactor friction. Classification and cleanup are separate from the decision to install a standing gate.

## Scope, cleanup, and enforcement

Resolve these independently from the request:

- **Scan scope:** named test diff/files by default, a directory, or the full suite. A larger scan never implies enforcement.
- **Action:** `Report` only, or `Clean` accepted findings. Run Phases 1–3 for clean and Phases 1–2 for report.
- **Cleanup scope:** defaults to the scan scope and never exceeds it. Directory/full cleanup changes tests and behavior-preserving fixtures only. Production fixes exposed by an `Excuse` become follow-ups unless explicitly approved.
- **Enforcement:** `None` by default, or explicitly `Strict` / `Ratchet`. `Full + Report + Ratchet` is valid for freezing debt without cleaning it.
- **Enforcement scope:** name it independently. Before any enforcement, run a read-only census of that full scope even when cleanup covers only a diff or directory. Never install a suite-wide gate from diff-only evidence.
- **Policy status:** enforcement requires an accepted project policy. The two-edit bar guides classification; each static ban still needs project-fit approval. Hand new policies to `correct` as a non-blocking proposal without adding a gate or baseline.

Discover dedicated directories (`tests/`, `test/`, `__tests__/`, `spec/`) and co-located tests (`*.test.*`, `*.spec.*`, `*_test.go`, `*_test.py`, inline Rust `#[cfg(test)]`) within scan scope. Run Phase 4 only for explicit enforcement of an accepted policy.

## Phase 1: Scan

Spawn a read-only subagent with the scoped test files. It evaluates every test against two imagined edits:

1. **Break observable behavior**: wrong return value, skipped or duplicated external side effect, violated boundary. If the test still passes, it proves nothing.
2. **Refactor internals**: rename/inline private helpers, reorder internal calls, change intermediate data structures while preserving outputs and external effects. If the test fails, it pins implementation details.

Classify each test:

- **Tautology**: asserts mocks returning what the test stubbed, computes expected output using the code under test, or checks loose truthiness where an exact value matters. `MUST KILL`.
- **Change Detector**: fails when internals move while behavior holds, including private helper calls, internal call counts/order, component state internals, or brittle implementation snapshots. `MUST KILL` or rewrite through the public interface.
- **Excuse**: asserts buggy or workaround behavior as if it were the spec. `MUST KILL` the test and flag the production workaround.
- **Skeleton**: `.skip` without a linked active issue, empty body, or zero real assertions. `MUST KILL` or implement/report missing coverage.
- **Behavior Guard**: drives the public interface with concrete inputs, derives expected results from requirements, catches edit #1, and survives edit #2. Keep and name the exact contract guarded.

For suites too large to review file-by-file, run a read-only triage pass first: rank and group candidates by low-signal / high-friction fingerprints (heavy mocking, surface UI copy/layout pinning, private-detail coupling, tests for retired one-off scripts), then adjudicate and clean in bounded module-level batches rather than freezing the whole suite indefinitely.

### Live mutation spot-check (critical modules)

On critical or high-risk modules (auth, billing, state machines, persistence, core parsers), upgrade imagined edit #1 to mechanical fault injection: run 3–8 small targeted mutations against the production code under test (flip a boundary operator, drop a guard clause, alter a return value or side effect), re-run the scoped tests, and record every surviving mutant as a `vacuously true` gap to tighten in Phase 3. Prefer a scratch copy or in-memory script when practical to stay fast and avoid dirtying the working tree; if editing in place, revert all temporary mutations and verify a clean diff before reporting or moving to Phase 3.

## Phase 2: Adjudicate

Audit the subagent's report before deleting or rewriting. Reject any finding that:

- escapes the scan scope;
- condemns a `Behavior Guard` without demonstrating which imagined edit it fails;
- keeps a test without naming the user-observable contract it protects;
- proposes deleting, rather than rewriting, the last guard covering a real defect regression, auth/tenant boundary, persistence invariant, or concurrency semantic.

When a sole guard is a `Change Detector`, mandate rewrite rather than naked deletion. Rerun a rejected scan once with the defect named.

## Phase 3: Clean

Act on accepted findings within cleanup scope:

- **Tautology / Dead Skeleton**: delete and remove orphaned mocks/fixtures.
- **Change Detector**: delete if another `Behavior Guard` proves the behavior; otherwise rewrite through the public API with concrete inputs and observable assertions. Assert error types/codes callers branch on, and mock only true external boundaries.
- **Excuse**: delete only with a behavior-preserving cleanup or an explicitly approved production fix. Replace it with a real `Behavior Guard`; otherwise report the production follow-up without weakening the test to manufacture green.

Run the scoped test suite, typecheck, and linter. Confirm every rewritten test passes and genuinely fails if its target behavior is inverted.

## Phase 4: Enforce accepted policy

Use `Strict` when the full enforcement-scope census is zero. Use `Ratchet` only when accepted debt remains and its shrink-only rollout is approved; no cleanup is required to freeze current debt.

Read [`../correct/SKILL.md`](../correct/SKILL.md) for tool selection, native suppression semantics, validation, baseline/allowlist boundaries, CI wiring, lightweight documentation, per-rule graduation, and retirement. This audit owns finding classification and cleanup, not a second enforcement policy.

## Report

Summarize scan scope, action, cleanup scope, enforcement scope and mode, policy status, tests deleted or rewritten with preserved contracts, production follow-ups, skips audited, verification results, and current debt per rule when applicable. State false-positive and coverage limitations without estimates or invented trends.
