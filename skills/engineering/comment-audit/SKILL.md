---
name: comment-audit
description: Diagnose comment rot, guilty suppressions, and clustered architectural excuses in a diff, directory, or repo; report root causes and next steps, and clean accepted findings only when requested.
disable-model-invocation: true
---

# Comment Audit

Comments are not inherently debt. Target tautologies, stale explanations, excuses, and guilty suppressions while preserving caller-facing contracts and external constraints—and recognize when clustered excuses or suppressions are symptoms of an underlying type, seam, or architecture defect.

This skill diagnoses and locates defects (and optionally cleans explicitly approved comment targets). It never installs standing lint gates, custom police scripts, or ratchet baselines.

## Scope and action

Resolve independently from the request:

- **Scan scope:** named diff/files by default, a directory, or the full repo.
- **Action:** `Report` by default (read-only diagnosis with routed next steps), or `Clean` only when explicitly requested or after the user approves the report. Run Phase 0 (when triggered) + Phases 1–2 for report, and Phase 3 only for approved cleanup.
- **Cleanup fence:** never exceeds the scan scope; changes only audit targets or behavior-preserving code. Production or architecture fixes exposed by `Excuse`, `Constraint`, or guilty suppressions are surfaced as root-cause proposals unless explicitly approved.
- **No standing gates here:** if a recurring defect class genuinely warrants automated prevention after root causes are addressed, hand the evidence to [`../correct/SKILL.md`](../correct/SKILL.md) as an explicit next-step option for the user to decide.

**Exemptions (keep list):**
- License and legal headers.
- Public API contract documentation (`docstring`s, exported JSDoc/TSDoc, Rustdoc, Go doc comments on exported symbols) that states caller-facing semantics not obvious from types. Narration on private helpers is not exempt.
- Formatter directives (`prettier-ignore`, `rustfmt::skip`) or lint suppressions whose rule is purely stylistic/faulty.
- Issue, RFC, or vendor-bug links explaining behavior forced by an external dependency, OS, browser, or protocol we cannot change.

## Phase 0: Systemic cluster check (directory / repo scope)

Run before or alongside file-by-file classification whenever auditing a directory or full repository; skip on narrow single-file or routine PR diff reviews.

Do not treat the existing codebase design as an untouchable premise while polishing comments around it. Group repeated `Excuse`, `Constraint` ("must call in order", "do not touch global X"), and `Suppression` (`@ts-ignore`, `# type: ignore`, `eslint-disable`, `# noqa`, `#[allow]`) sites by shared cause:

- When multiple files repeat the same workaround comment or suppression to cope with a broken type boundary, implicit global initialization order, leaky adapter, or missing runtime invariant, **elevate the cluster as a single structural root cause** at the top of the report.
- Recommend fixing the underlying type, seam, or invariant first rather than deleting symptoms or proposing a comment-count check.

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

Audit the report against real code before reporting or editing. Reject findings that:

- cross the scan scope or touch exempt public API docs / license headers;
- label `Stale` without verifying current behavior;
- keep a `Constraint` or `Suppression` without concrete proof of an unchangeable external boundary.

The burden of proof sits with keeping a comment. Delete or encode an unproven keep. Rerun a rejected scan once with the specific defect named.

## Phase 3: Clean (only when explicitly requested or approved)

Skip this phase in `Report` mode.

Apply accepted actions within cleanup scope:

- **Tautology / Stale**: delete cleanly.
- **Excuse / Guilty Suppression**: remove only with a behavior-preserving cleanup or an explicitly approved production fix. Otherwise retain the minimal safe boundary and report the production follow-up. Never bolt on symptom guards.
- **Decision Record**: if the repo maintains ADRs or architecture docs, draft the entry for user review and delete the inline sermon; otherwise condense or ask before creating a new doc directory.
- **Constraint**: when an internal invariant needs protection, encode it as a type, assertion, test, or approved check, then delete the prose warning.

Run the project's lint, typecheck, and targeted tests on touched paths. Fix regressions at their root cause before reporting.

## Report

Present findings in priority order so the user can choose the right intervention:

1. **Structural root-cause clusters (Phase 0, when run)**: repeated excuses, ordering constraints, or suppressions pointing to shared type, seam, or architecture defects.
2. **Scoped comment & suppression findings (and cleanup results, if Phase 3 ran)**: comments to delete, suppressions resolved or kept with reasons, ADR drafts, and verification results.
3. **Routed next steps**: clearly separate (a) underlying code/type/seam fixes to tackle first, (b) safe comment/suppression cleanup, and (c) any recurring mistake class worth handing to [`../correct/SKILL.md`](../correct/SKILL.md) for the user to evaluate. State coverage limitations without estimates or invented trends.
