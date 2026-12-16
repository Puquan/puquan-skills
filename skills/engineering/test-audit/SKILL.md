---
name: test-audit
description: Diagnose test harness flaws, pyramid inversion, and low-signal tests in a diff, directory, or suite using the two-edit behavior bar; report root causes and next steps, and clean accepted findings only when requested.
disable-model-invocation: true
---

# Test Audit

A test earns its place only when it **fails if observable behavior breaks** and **passes if internal implementation changes**. Everything else is dead weight or refactor friction—and when low-signal tests appear at scale, the defect is often in the test harness or production seams rather than individual test files.

This skill diagnoses and locates defects (and optionally cleans explicitly approved test targets). It never installs standing lint gates, custom police scripts, or ratchet baselines.

## Scope and action

Resolve independently from the request:

- **Scan scope:** named test diff/files by default, a directory, or the full suite.
- **Action:** `Report` by default (read-only diagnosis with routed next steps), or `Clean` only when explicitly requested or after the user approves the report. Run Phase 0 (when triggered) + Phases 1–2 for report, and Phase 3 only for approved cleanup.
- **Cleanup fence:** never exceeds the scan scope; touches tests and behavior-preserving fixtures only. Production seams or harness redesigns exposed by the audit are surfaced as root-cause proposals rather than silently patched around.
- **No standing gates here:** if a recurring defect class genuinely warrants automated prevention after root causes are addressed, hand the evidence to [`../correct/SKILL.md`](../correct/SKILL.md) as an explicit next-step option for the user to decide.

Discover dedicated directories (`tests/`, `test/`, `__tests__/`, `spec/`) and co-located tests (`*.test.*`, `*.spec.*`, `*_test.go`, `*_test.py`, inline Rust `#[cfg(test)]`) within scan scope.

## Phase 0: Structural pre-check (directory / suite scope)

Run before file-by-file scanning whenever auditing a directory or full suite—or when a small diff modifies shared test fixtures or harness setup. Skip on narrow single-file or routine PR diff reviews.

Treat the existing test harness, fixtures, and module boundaries as **suspects to verify**, never as fixed premises to patch on top of. Inspect real harness code, configs, and test execution behavior (not docs or test names):

1. **Harness & isolation reality**:
   - **Auth & tenant semantics**: do fixtures run under the real permission/tenant model, or bypass it (superuser roles, disabled RLS, skipped auth middleware, hardcoded admin context)?
   - **State & environment isolation**: can tests leak DB rows, caches, or global singletons across tests, depend on execution order, or accidentally hit local dev state/databases?
   - **Cross-layer fidelity**: do tests exercise real routing, serialization, validation, and transaction boundaries, or bypass them to call internal helpers directly?
2. **Test pyramid balance**: is the suite inverted—dominated by heavy-mock unit tests while real-dependency contract/integration tests covering core seams are sparse or excluded from CI?
3. **Upstream production seams**: when heavy mocking or brittle fixtures recur across modules, trace whether production code forces it via hardwired global singletons, hidden state, or constructed-inside dependencies (see [`../codebase-design/SKILL.md`](../codebase-design/SKILL.md)).

**Stop-and-surface rule:** if Phase 0 finds a broken harness or missing production seams causing systemic test rot, put those structural root causes at the top of the report and **pause bulk test rewrites**. Recommend fixing the harness or opening thin production seams first rather than polishing individual tests on a broken foundation.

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

For suites too large to review file-by-file, run a read-only triage pass first: rank and group candidates by low-signal / high-friction fingerprints (heavy mocking, surface UI copy/layout pinning, private-detail coupling, tests for retired one-off scripts), then adjudicate in bounded module-level batches.

### Live mutation & isolation spot-check (critical modules)

On critical or high-risk modules (auth, tenant isolation, billing, state machines, persistence, core parsers), upgrade imagined edit #1 to mechanical fault injection: run 3–8 small targeted mutations against the production code or permission/isolation boundary under test (flip a boundary operator, drop an auth/tenant guard, alter a return value or side effect), re-run the scoped tests, and record every surviving mutant as a `vacuously true` gap. Prefer a scratch copy or in-memory script when practical to stay fast and avoid dirtying the working tree; if editing in place, revert all temporary mutations and verify a clean diff before reporting or moving to Phase 3.

## Phase 2: Adjudicate

Audit the subagent's report before reporting or cleaning. Reject any finding that:

- escapes the scan scope;
- condemns a `Behavior Guard` without demonstrating which imagined edit it fails;
- keeps a test without naming the user-observable contract it protects;
- proposes deleting, rather than rewriting, the last guard covering a real defect regression, auth/tenant boundary, persistence invariant, or concurrency semantic.

When a sole guard is a `Change Detector`, mandate rewrite rather than naked deletion (or flag the missing production seam if a behavior rewrite is blocked). Rerun a rejected scan once with the defect named.

## Phase 3: Clean (only when explicitly requested or approved)

Skip this phase in `Report` mode, and pause before bulk cleanup if Phase 0 uncovered an unfixed harness or production-seam root cause that would make rewrites throwaway work.

Act on accepted findings within cleanup scope:

- **Tautology / Dead Skeleton**: delete and remove orphaned mocks/fixtures.
- **Change Detector**: delete if another `Behavior Guard` proves the behavior; otherwise rewrite through the public API with concrete inputs and observable assertions. Assert error types/codes callers branch on, and mock only true external boundaries.
- **Excuse**: delete only with a behavior-preserving cleanup or an explicitly approved production fix. Replace it with a real `Behavior Guard`; otherwise report the production follow-up without weakening the test to manufacture green.

Run the scoped test suite, typecheck, and linter. Confirm every rewritten test passes and genuinely fails if its target behavior is inverted.

## Report

Present findings in priority order so the user can choose the right intervention:

1. **Structural root causes (Phase 0, when run)**: harness auth/isolation defects, pyramid inversion, and production seam blockers (referencing [`../codebase-design/SKILL.md`](../codebase-design/SKILL.md) where module seams must change first).
2. **Scoped test findings (and cleanup results, if Phase 3 ran)**: tests to delete or rewrite with preserved contracts, live mutation survivors, skips audited, and verification results.
3. **Routed next steps**: clearly separate (a) harness/architecture fixes to tackle first, (b) bounded test cleanup safe to run now, and (c) any recurring mistake class worth handing to [`../correct/SKILL.md`](../correct/SKILL.md) for the user to evaluate. State coverage limitations without estimates or invented trends.
