---
name: correct
description: Diagnose recurring mistake classes across independent work units, or explicitly harden a repo. Automatic use is read-only and non-blocking; accepted rules can be enforced, while new policies require approval.
---

# Correct

Coordinate maintainable safeguards for repeated mistakes. A lint or ratchet is an implementation choice, not evidence that a rule is a best practice.

## 1. Trigger and authority

An explicit `/correct` may request an audit or implementation. Automatic invocation requires the same failure class in at least two independent work units, commits, PRs, or sessions; retries and corrections inside one task do not qualify.

Automatic detection is read-only and non-blocking: report the evidence and, when useful, a proposal. Do not change lint, baselines, CI, or project policy inside a feature run, and do not block its delivery. Implementation requires an explicit `/correct` request or confirmed separate unit.

## 2. Establish evidence and policy status

Cite each occurrence and name the shared cause and consequence. Similar symptoms with different causes are separate classes.

Find an authoritative source: accepted ADR, engineering/testing standard, approved spec, explicit user decision, or existing enforced configuration.

- **Accepted rule:** identify the enforcement gap and continue only with implementation authority.
- **Proposed rule:** research and present a proposal without adding checks, baselines, suppressions, or mandatory policy text.

Ground proposals in product/regulatory/domain requirements, project evidence, current official tool documentation, then other authoritative engineering evidence. Model knowledge is a hypothesis. Seek legitimate counterexamples before recommending a ban.

Use a **light proposal** of at most five lines for an existing standard-tool rule: evidence, rule, current debt, counterexample check, rollout. Use a **full proposal** for custom checks, new dependencies, architectural bans, or baselines: evidence and local constraint, alternatives, scope and counterexamples, costs, rollout and exceptions, and removal condition. Verification is an acceptance gate, not proposal bureaucracy.

In an interactive explicit run, wait for policy approval before implementing a new rule. In an autonomous parent task, attach the proposal as a non-blocking output and continue the parent task.

## 3. Census and rollout

Name the enforcement scope independently of cleanup. Before any gate, run a read-only census of that full scope even if only a diff was cleaned. Support freezing current debt with `Report + Ratchet` and no cleanup.

- **Zero findings:** install `Strict` with no baseline.
- **Accepted remaining debt:** use the least invasive native transition, or a custom ratchet only when native mechanisms cannot provide the required semantics.
- **Intentionally allowed findings:** use a reasoned allowlist, whether permanent or retained until a named migration. Do not put them in a shrink-only debt baseline.

Prefer current native mechanisms after checking official docs:

- **ESLint:** bulk suppressions can preserve exact existing findings; prune unused suppressions as debt is fixed.
- **Ruff:** fix first. Inline `noqa` is precise but not a ratchet; per-file ignores can allow new same-rule debt in that file. `RUF100` cleans unused `noqa`, not stale per-file ignores.
- **Biome:** overrides provide coverage rollout, not debt ratcheting. Inline suppressions are for narrow exceptions, not bulk debt by default.
- **Pyright:** prefer native `include` / `exclude` / `strict` paths and execution environments. Add a coverage manifest only when native config cannot enforce a required default such as new-file inclusion. Switch to a root include plus documented exclusions when that is simpler and verified, without a fixed coverage-percentage threshold.

A custom count ratchet is a last resort for deterministic custom rules with accepted remaining debt. Debt caps shrink to zero; allowlisted guards are not debt. Each rule graduates independently: once its full scan is zero, make that rule strict and reject new baseline entries for it without waiting for other rules.

## 4. Implement and verify

Choose the weakest sufficient mechanism: delete dead code and legacy patterns so agents cannot imitate them (using AST-based codemods rather than find-and-replace for repo-wide migrations), remove unsupported paths through architecture, represent illegal states through types, use standard linters plus module-boundary or dead-code checks for deterministic patterns, custom static checks only for gaps, behavior tests for observable behavior, and concise docs for judgment.

Before broad rollout, prove:

- real historical mistakes fail;
- repaired code and representative legitimate counterexamples pass;
- parsing, I/O, and configuration failures fail closed rather than silently reporting zero findings;
- diagnostics explain the invariant, consequence, and practical fix;
- local hooks provide fast feedback and CI runs the full authoritative gate.

Do not manufacture green through broad suppressions, mechanical renaming such as removing `_` prefixes, weaker assertions, deleted guards, or relaxed configuration. Narrow a rule when legitimate-code false positives reveal a bad boundary.

Reuse `comment-audit` and `test-audit` for their classification and cleanup. This skill coordinates legitimacy, rollout, and verification without duplicating scanners.

## 5. Keep it operable and removable

Standard-tool rules need no rule card. For custom gates, keep at most one row in an existing engineering-guide table: rule, authoritative source, command, legitimate exceptions, and removal condition. Keep detailed scope and diagnostics in the checker and its failure output.

Do not build cross-run trend state; Git diff shows baseline changes. For large baselines, offer current per-rule counts and affected-file totals through the existing checker or an optional summary, with a pointer to the table row. A green gate proves only its actual coverage.

When debt reaches zero, remove its entries and temporary scaffolding. When architecture or types make a check redundant, remove it. Reassess broad bans against false positives and legitimate patterns.

## Completion

Report independent evidence, policy status, enforcement and cleanup scopes, chosen mechanism and alternatives, negative/positive/counterexample proof, CI wiring, current debt or allowlist semantics, and remaining limitations. A proposal changes no project policy. An audit with no justified intervention ends without manufacturing a rule.
