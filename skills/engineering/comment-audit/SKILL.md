---
name: comment-audit
description: Audit comments and suppressions in a diff or directory, delete dead or excuse comments, fix underlying hacks, and optionally install a comment ratchet.
disable-model-invocation: true
---

# Comment Audit

Comments are debt unless proven otherwise. Run the phases in order without widening the scope fence mid-run.

## Scope & Mode

Determine scope and mode from the caller's arguments:

- **Diff mode (default when no directory/full-repo scope or `ratchet` flag is given)**: audit the caller's named files/diff, or `git diff main...HEAD` plus working-tree changes (`HEAD` / base branch fallback). Run **Phase 1 -> Phase 2 -> Phase 3** (skip Phase 4 so routine self-checks never inject repo hooks uninvited).
- **Ratchet mode (when auditing a directory, full repo, or when `ratchet` / `enforce` is requested)**: run all four phases (**Scan -> Adjudicate -> Clean -> Enforce**).

**Exemptions (keep list)**:
- License and legal headers.
- Public API contract documentation (`docstring`s, exported JSDoc/TSDoc, Rustdoc, Go doc comments on exported symbols) that state caller-facing semantics not obvious from types. Narration on private helpers is not exempt.
- Formatter directives (`prettier-ignore`, `rustfmt::skip`) or lint suppressions whose rule is purely stylistic/faulty.
- Issue, RFC, or vendor-bug links explaining behavior forced by an external dependency, OS, browser, or protocol we cannot change.

## Phase 1: Scan

Spawn a read-only subagent with the exact scope and exemptions above. It classifies every non-exempt comment and suppression:

- **Tautology**: restates what names, types, or control flow already show, including section banners and commented-out code corpses. `MUST KILL`.
- **Stale**: contradicts or trails current code semantics (verify git history or live callers before marking stale). `MUST KILL`.
- **Excuse**: justifies a workaround, surprise, or brittle design in *our* code (`fine for now`, `too risky`, `workaround for...`). `MUST KILL` the comment and flag the symbol for a root-cause refactor.
- **Decision Record**: explains a genuine architectural tradeoff across modules. Candidate for an ADR or design doc, not inline prose.
- **Constraint**: warns `IMPORTANT`, `do not remove`, or `do not reorder`. Trace the symbol and callers first: survives *only* with proof the constraint comes from an external boundary we cannot reshape; otherwise treat as an encoding candidate or `Excuse`.
- **Suppression**: `@ts-ignore`, `@ts-expect-error`, `eslint-disable`, `# type: ignore`, `# noqa`, `#[allow(...)]`, `biome-ignore`. Look up what the suppressed check guards: if it hides a real type, correctness, or safety bug, mark `MUST KILL` for a root-cause fix; keep only proven third-party type gaps or pedantic style rules with a narrow scope.

The subagent returns every finding with `file:line`, classification, and concrete code evidence.

## Phase 2: Adjudicate

Audit the subagent's report against the real code before editing. Reject any finding that:

- crosses the scope fence or touches exempt public API docs / license headers;
- labels a comment `Stale` without verifying current behavior;
- keeps a `Constraint` or `Suppression` without concrete proof of an unchangeable external boundary.

The burden of proof sits with keeping a comment: when a keep remains unproven after tracing the code, delete or encode it. If the report fails these checks, rerun once with the specific defect named.

## Phase 3: Clean

Apply accepted actions within scope:

- **Tautology / Stale** -> delete cleanly.
- **Excuse / Guilty Suppression** -> delete the comment or suppression and land the smallest root-cause fix in scope (rename, extract, tighten types, delete dead path, remove workaround). Never bolt on symptom guards. If the root cause sits outside scope, keep the minimal safe boundary or report the exact out-of-scope follow-up without widening the diff.
- **Decision Record** -> if the repo maintains ADRs or architecture docs (check `docs/adr/`, `docs/decisions/`, etc.), draft the entry for user review and delete the inline sermon; otherwise condense or ask before creating a new doc directory.
- **Constraint** -> when an internal invariant needs protection, encode it as a type, assertion, test, or lint check (ask first if non-trivial), then delete the prose warning.

Run the project's lint, typecheck, and targeted tests on touched paths. Fix every regression at the root cause before reporting.

## Phase 4: Enforce (Ratchet Mode Only)

Lock in progress so comments only trend down:

1. Snapshot surviving scoped comments as the grandfathered baseline so existing debt doesn't block unrelated work.
2. Inspect the repo's existing hook/lint stack (`lefthook`, `husky`, `pre-commit`, `eslint`, `biome`, CI scripts) and wire a diff-based check matching that stack that flags newly added non-exempt comments or unapproved suppressions in scoped paths. Ask before introducing a new hook tool if the repo has none.
3. Record the policy in the repo's existing contributing/engineering doc if one exists.

## Report

Summarize: mode & scope, comments deleted, suppressions resolved vs. kept (with reasons), root-cause fixes landed, constraints encoded, ADR drafts/open follow-ups, and verification commands run. In Ratchet Mode, append a rough lines-shed estimate (classification counts x expected kill rate, method stated).
