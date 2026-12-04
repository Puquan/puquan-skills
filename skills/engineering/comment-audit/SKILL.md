---
name: comment-audit
description: Audit comments and suppressions in a diff, directory, or repo; clean accepted findings and optionally enforce an accepted policy with strict or ratchet rollout.
disable-model-invocation: true
---

# Comment Audit

Comments are not inherently debt. Target tautologies, stale explanations, excuses, and guilty suppressions while preserving caller-facing contracts and external constraints. Classification requires evidence; installing a standing gate is a separate policy and rollout decision.

## Scope, cleanup, and enforcement

Resolve these independently from the request:

- **Scan scope:** named diff/files by default, a directory, or the full repo. A larger scan never implies enforcement.
- **Action:** `Report` only, or `Clean` accepted findings. Run Phases 1–3 for clean and Phases 1–2 for report.
- **Cleanup scope:** defaults to the scan scope and never exceeds it. Directory/full cleanup changes only audit targets or behavior-preserving code. Production behavior fixes from `Excuse` or guilty suppressions become follow-ups unless explicitly approved.
- **Enforcement:** `None` by default, or explicitly `Strict` / `Ratchet`. `Full + Report + Ratchet` is valid for freezing debt without cleaning it.
- **Enforcement scope:** name it independently. Before any enforcement, run a read-only census of that full scope even when cleanup covers only a diff or directory. Never install a repo-wide gate from diff-only evidence.
- **Policy status:** enforcement requires an accepted project policy. For a new policy, produce no gate or baseline; hand the evidence to `correct` as a non-blocking proposal.

Run Phases 1–3 without widening the scope fence, then Phase 4 only for explicit enforcement of an accepted policy.

**Exemptions (keep list):**
- License and legal headers.
- Public API contract documentation (`docstring`s, exported JSDoc/TSDoc, Rustdoc, Go doc comments on exported symbols) that states caller-facing semantics not obvious from types. Narration on private helpers is not exempt.
- Formatter directives (`prettier-ignore`, `rustfmt::skip`) or lint suppressions whose rule is purely stylistic/faulty.
- Issue, RFC, or vendor-bug links explaining behavior forced by an external dependency, OS, browser, or protocol we cannot change.

## Phase 1: Scan

Spawn a read-only subagent with the exact scan scope and exemptions. It classifies every non-exempt comment and suppression:

- **Tautology**: restates what names, types, or control flow already show, including section banners and commented-out code corpses. `MUST KILL`.
- **Stale**: contradicts or trails current code semantics; verify history or live callers first. `MUST KILL`.
- **Excuse**: justifies a workaround, surprise, or brittle design in our code. Flag the symbol for a root-cause refactor.
- **Decision Record**: explains a genuine architectural tradeoff across modules. Candidate for an ADR or design doc, not inline prose.
- **Constraint**: warns `IMPORTANT`, `do not remove`, or `do not reorder`. Trace the symbol and callers first; it survives only with proof of an external boundary we cannot reshape. Otherwise treat it as an encoding candidate or `Excuse`.
- **Suppression**: `@ts-ignore`, `@ts-expect-error`, `eslint-disable`, `# type: ignore`, `# noqa`, `#[allow(...)]`, `biome-ignore`. Look up what the suppressed check guards. Hide no real type, correctness, or safety bug; keep only proven third-party type gaps or pedantic style rules with a narrow scope.

Return every finding with `file:line`, classification, and concrete code evidence.

## Phase 2: Adjudicate

Audit the report against real code before editing. Reject findings that:

- cross the scan scope or touch exempt public API docs / license headers;
- label `Stale` without verifying current behavior;
- keep a `Constraint` or `Suppression` without concrete proof of an unchangeable external boundary.

The burden of proof sits with keeping a comment. Delete or encode an unproven keep. Rerun a rejected scan once with the specific defect named.

## Phase 3: Clean

Apply accepted actions within cleanup scope:

- **Tautology / Stale**: delete cleanly.
- **Excuse / Guilty Suppression**: remove only with a behavior-preserving cleanup or an explicitly approved production fix. Otherwise retain the minimal safe boundary and report the production follow-up. Never bolt on symptom guards.
- **Decision Record**: if the repo maintains ADRs or architecture docs, draft the entry for user review and delete the inline sermon; otherwise condense or ask before creating a new doc directory.
- **Constraint**: when an internal invariant needs protection, encode it as a type, assertion, test, or lint check with approval for non-trivial work, then delete the prose warning.

Run the project's lint, typecheck, and targeted tests on touched paths. Fix regressions at their root cause before reporting.

## Phase 4: Enforce accepted policy

Use `Strict` when the full enforcement-scope census is zero. Use `Ratchet` only when accepted debt remains and its shrink-only rollout is approved; no cleanup is required to freeze current debt.

Read [`../correct/SKILL.md`](../correct/SKILL.md) for tool selection, native suppression semantics, validation, baseline/allowlist boundaries, CI wiring, lightweight documentation, per-rule graduation, and retirement. This audit owns finding classification and cleanup, not a second enforcement policy.

## Report

Summarize scan scope, action, cleanup scope, enforcement scope and mode, policy status, comments deleted, suppressions resolved or kept with reasons, production follow-ups, constraints encoded, ADR drafts, verification results, and current debt when applicable. State coverage limitations without estimates or invented trends.
