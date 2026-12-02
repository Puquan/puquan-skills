---
name: test-audit
description: Audit tests in a diff or suite using the two-edit behavior test, delete or rewrite tautologies and change detectors, and optionally install a test-quality ratchet.
disable-model-invocation: true
---

# Test Audit

A test earns its place only when it **fails if observable behavior breaks** and **passes if internal implementation changes**. Everything else is dead weight or refactor friction. Run the phases in order without widening the scope fence mid-run.

## Scope & Mode

Determine scope and mode from the caller's arguments:

- **Diff mode (default when no directory/full-suite scope or `ratchet` flag is given)**: audit test files in the caller's named files/diff, or `git diff main...HEAD` plus working-tree changes. Run **Phase 1 -> Phase 2 -> Phase 3** (skip Phase 4 so routine self-checks never inject repo hooks uninvited).
- **Ratchet mode (when auditing a test directory, full suite, or when `ratchet` / `enforce` is requested)**: run all four phases (**Scan -> Adjudicate -> Clean -> Enforce**).

**Test file discovery**: cover both dedicated directories (`tests/`, `test/`, `__tests__/`, `spec/`) and co-located test files (`*.test.*`, `*.spec.*`, `*_test.go`, `*_test.py`, inline Rust `#[cfg(test)]` modules) within scope. Production code stays untouched unless an `Excuse` test exposes a production workaround that needs a root-cause fix.

## Phase 1: Scan

Spawn a read-only subagent with the scoped test files. It evaluates every test against **two imagined edits**:

1. **Break observable behavior** (wrong return value, skipped or duplicated external side effect, violated boundary). If the test still passes, it proves nothing.
2. **Refactor internals** (rename/inline private helpers, reorder internal calls, change intermediate data structures while preserving public outputs and external effects). If the test fails, it pins implementation details.

Classify each test:

- **Tautology**: passes even when behavior breaks: asserts mocks returning what the test stubbed, computes expected output using the code under test, or checks loose truthiness (`toBeDefined()`) where an exact value matters. `MUST KILL`.
- **Change Detector**: fails when internals move while behavior holds: asserts private helper calls, internal call counts/order, component state internals, or brittle implementation snapshots. `MUST KILL` or **rewrite through the public interface**.
- **Excuse**: asserts buggy or workaround behavior as if it were the spec. `MUST KILL` the test and flag the production workaround for a root-cause fix.
- **Skeleton**: `.skip` without a linked active issue, empty body, or zero real assertions. `MUST KILL` or implement/report missing coverage.
- **Behavior Guard**: drives the public interface with concrete inputs, derives expected results from requirements, catches edit #1, and survives edit #2. **Keep** (name the exact contract it guards).

## Phase 2: Adjudicate

Audit the subagent's report before deleting or rewriting. Reject any finding that:

- escapes the scope fence;
- condemns a `Behavior Guard` without demonstrating which imagined edit it fails;
- keeps a test without naming the user-observable contract it protects;
- proposes deleting (rather than rewriting) the **last guard** covering a real defect regression, auth/tenant boundary, persistence invariant, or concurrency semantic.

When a test is the sole guard of real behavior but written as a `Change Detector`, mandate **rewrite**, never naked deletion. Rerun a rejected scan once with the defect named.

## Phase 3: Clean

Act on accepted findings within scope:

- **Tautology / Dead Skeleton** -> delete, and remove orphaned mocks/fixtures left behind.
- **Change Detector** -> delete if another `Behavior Guard` already proves the behavior; otherwise **rewrite** through the public API with concrete inputs and observable assertions (assert error types/codes callers branch on, not brittle prose messages; mock only true external boundaries).
- **Excuse** -> delete the excuse test, fix the smallest root-cause bug in production if in scope, and replace with a real `Behavior Guard` (or report out-of-scope production work explicitly).

Run the scoped test suite, typecheck, and linter. Confirm every rewritten test passes and genuinely fails if its target behavior is inverted.

## Phase 4: Enforce (Ratchet Mode Only)

Prevent dead-weight tests from creeping back:

1. Record surviving legacy violations as a grandfathered baseline so only new/touched tests are gated.
2. Match the repo's existing lint/hook stack (`eslint-plugin-vitest` / `jest`, `biome`, `lefthook`, `husky`, `pre-commit`, CI scripts) to block newly added anti-patterns: unlinked `.skip`/`.only`, empty test blocks, zero-assertion tests, or internal spy call-count assertions where lintable. Ask before adding new dependencies or hook runners.
3. Document the two-edit test bar in the repo's existing testing/contributing guide if one exists.

## Report

Summarize: mode & scope, tests deleted, tests rewritten (naming the preserved contracts), root-cause fixes landed, skips audited, and test-runner verification output. In Ratchet Mode, append a rough lines-shed estimate (classification counts x expected kill rate, method stated).
