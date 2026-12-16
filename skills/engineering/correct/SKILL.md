---
name: correct
description: Diagnose recurring mistake classes across independent work units, or explicitly harden a repo. Automatic use is read-only and non-blocking; accepted rules can be enforced, while new policies require approval.
---

# Correct

Coordinate maintainable safeguards for repeated mistakes—and retire bloated checks that have become debt themselves. A lint or custom script is an implementation cost, not proof that a rule is good engineering.

## 1. Trigger and authority

An explicit `/correct` may request an audit or implementation. Automatic invocation requires the same failure class in at least two independent work units, commits, PRs, or sessions; retries and corrections inside one task do not qualify.

Automatic detection is read-only and non-blocking: report the evidence and, when useful, a proposal. Do not change lint, baselines, CI, or project policy inside a feature run, and do not block its delivery. Implementation requires an explicit `/correct` request or confirmed separate unit.

## 2. Establish evidence and policy status

Cite each occurrence and name the shared cause and consequence. Similar symptoms with different causes are separate classes.

Find an authoritative source: accepted ADR, engineering/testing standard, approved spec, explicit user decision, or existing enforced configuration.

- **Accepted rule:** identify the enforcement gap and continue only with implementation authority.
- **Proposed rule:** research and present a proposal without adding checks, baselines, suppressions, or mandatory policy text.

Ground proposals in product/regulatory/domain requirements, project evidence, current official tool documentation, then other authoritative engineering evidence. Model knowledge is a hypothesis. Seek legitimate counterexamples before recommending a ban.

Use a **light proposal** of at most five lines for an existing standard-tool rule: evidence, rule, current debt, counterexample check, rollout. Use a **full proposal** for custom checks, new dependencies, architectural bans, or transition allowlists: evidence and local constraint, why deletion/architecture/types/standard tools cannot solve it, scope and counterexamples, ongoing maintenance cost, rollout and exceptions, and removal condition. Verification is an acceptance gate, not proposal bureaucracy.

In an interactive explicit run, wait for policy approval before implementing a new rule. In an autonomous parent task, attach the proposal as a non-blocking output and continue the parent task.

## 3. Census and rollout

Name the enforcement scope independently of any cleanup. Before installing a gate, run a read-only census of that full scope even if the trigger came from a single diff.

- **Zero findings:** install `Strict` with no transition scaffolding.
- **Localized legacy debt covered by a standard tool:** use the least invasive native transition mechanism (with an explicit exit condition) only while burning down a bounded backlog.
- **Widespread or cross-module debt:** **stop and escalate instead of freezing debt.** When a census hits dozens of files or spans multiple modules, the codebase has a structural root cause (missing seam, flawed harness, dead legacy mechanism) or the proposed rule is mis-scoped. Present a subtraction or architecture/harness convergence proposal rather than adding a custom checker or count baseline.
- **Intentionally allowed findings:** use a reasoned allowlist, whether permanent or retained until a named migration. Never mix legitimate exceptions with debt.

Prefer current native mechanisms after checking official docs:

- **ESLint:** bulk suppressions can isolate exact localized legacy findings while they are cleaned up; prune unused suppressions as debt is fixed.
- **Ruff:** fix first. Inline `noqa` is precise for narrow sites; per-file ignores can allow new same-rule debt in that file. `RUF100` cleans unused `noqa`, not stale per-file ignores.
- **Biome:** overrides provide scoped rollout for directories, not debt freezing. Inline suppressions are for narrow exceptions, not bulk debt.
- **Pyright:** prefer native `include` / `exclude` / `strict` paths and execution environments. Switch to a root include plus documented exclusions when simpler and verified, without inventing coverage manifests or fixed coverage-percentage thresholds.

Each rule graduates independently: once its full scan is zero, make it strict immediately without waiting for other rules.

## 4. Implement and verify

Choose the weakest sufficient mechanism, **favoring subtraction over new checks**:

1. Delete dead code, obsolete patterns, and parallel legacy paths so agents cannot imitate them (using AST-based codemods rather than find-and-replace for repo-wide migrations).
2. Remove unsupported paths through architecture or seams so callers cannot express the mistake.
3. Represent illegal states through types and schemas.
4. Enable native standard-linter, typechecker, module-boundary, or dead-code rules.
5. Add a custom static check **only as a last resort** when steps 1–4 genuinely cannot close the gap and the checker stays small, deterministic, and low-maintenance. Treat custom checker code and its test suite as ongoing liability: never build heavy custom AST/regex police scripts to eliminate a few lines of prose or mask an unfixed architectural seam.
6. Use behavior tests for observable contracts, and concise docs only for irreducible judgment.

Before broad rollout, prove:

- real historical mistakes fail;
- repaired code and representative legitimate counterexamples pass;
- parsing, I/O, and configuration failures fail closed rather than silently reporting zero findings;
- diagnostics explain the invariant, consequence, and practical fix;
- local hooks provide fast feedback and CI runs the full authoritative gate.

Do not manufacture green through broad suppressions, mechanical renaming such as removing `_` prefixes, weaker assertions, deleted guards, or relaxed configuration. Narrow a rule when legitimate-code false positives reveal a bad boundary.

Consume findings from `comment-audit` and `test-audit` when users escalate recurring mistake classes for enforcement; this skill owns rule legitimacy, subtraction-first mechanism choice, rollout, and gate retirement without duplicating scanners.

## 5. Keep it operable and removable

Standard-tool rules need no rule card. For custom gates, keep at most one row in an existing engineering-guide table: rule, authoritative source, command, legitimate exceptions, and removal condition. Keep detailed scope and diagnostics in the checker and its failure output.

Do not build cross-run trend state; Git diff shows transition changes. A green gate proves only its actual coverage.

Actively **subtract and retire** bloated enforcement:

- When legacy transition entries reach zero, delete them and any temporary scaffolding immediately.
- When architecture, types, or a standard tool makes a custom check redundant, delete the custom check and its tests.
- When an existing custom checker or legacy baseline has accumulated high maintenance cost, noisy false positives, or stagnant multi-module debt, propose retiring it in favor of deleting the dead mechanism or fixing the underlying seam rather than patching the checker.

## Completion

Report independent evidence, policy status, enforcement scope, chosen mechanism and subtraction alternatives considered, negative/positive/counterexample proof, CI wiring, any native transition or allowlist exit condition, gates retired, and remaining limitations. A proposal changes no project policy. An audit with no justified intervention ends without manufacturing a rule.
