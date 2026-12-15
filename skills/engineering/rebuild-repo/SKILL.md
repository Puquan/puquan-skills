---
name: rebuild-repo
description: Audit an existing repository against puquan-skills invariants—gates, CI/hooks, agent prose, ADRs, and debt baselines—and execute an approved staged rebuild.
disable-model-invocation: true
---

# Rebuild Repo

Audit and rebuild an existing repository whose quality gates, agent instructions, ADRs, or debt baselines have drifted into prose theater or sediment.

Use [`../setup-repo/SKILL.md`](../setup-repo/SKILL.md) when aligning existing repo config without changing policies, rewriting baselines, or deleting records; use this skill when remediation requires replacing or tightening gates/CI, converting paper gates into checks, rewriting debt baselines, or retiring obsolete docs, ADRs, or scaffolding. Full remediation delegates to sibling skills in this collection (`setup-repo`, `correct`, `no-prose`, `domain-modeling`, `test-audit`, `comment-audit`).

## Operating rules

- **Audit read-only first**: inspect the whole repo and present one evidenced rebuild plan before editing any file, baseline, ADR, or CI workflow.
- **Approval classes**: tag every planned item as `Mechanical` (broken links, dead CI configs, stale path ignores, secret-exposure reports), `Policy` (new or stricter checks, baseline ratchets), `Deletion` (retiring ADRs, plans, scaffolding, or prose), or `Forge-side` (branch protection, required checks, merge rules).
- **Single source of truth**: delegate each remediation domain to its owning sibling skill instead of inventing parallel rules.
- **Guardrail continuity**: keep operational, runtime, privacy, and security guardrails intact until enforcing code or checks exist and pass verification.
- **Language preservation**: keep each edited document in the repository's established documentation language rather than translating docs as a rebuild side effect.
- **Never self-approve external side effects**: do not push, commit, rewrite Git history, or mutate forge branch-protection or merge settings unless explicitly instructed.

## 1. Scope and forensic audit

Resolve scope from the user's request (default: full repository root) and run a read-only forensic pass using [`AUDIT-CATALOG.md`](./AUDIT-CATALOG.md).

Inspect Git state first (`git status --short`, current branch, remotes, active hooks, CI directories) and preserve unrelated dirty work. Run the audit in two dependency-ordered stages (using read-only subagents when available, passing each only its section of `AUDIT-CATALOG.md`):

1. **Stage 1a — Gates, CI & Tooling (run first)**: forge vs. CI alignment (or local-only hook authority when no remote exists), server-side coverage gaps, false-green diff-only or fail-open checks, permissive lint/type configs, dependency/environment drift, un-wired tools, broken hooks, dead entrypoints, committed secrets, stale path ignores, and zombie transition scaffolding. Output an **active-check inventory** listing what actually runs and fails closed.
2. **Stage 1b — Run in parallel after Stage 1a**, injecting the **active-check inventory** into both prompts:
   - **Agent Prose & Paper Gates**: byte/file inventory of every `AGENTS.md`, `CLAUDE.md`, rule/skill directory, `docs/agents/**`, `DESIGN.md` (anywhere in the repo), and architecture/standards docs; nested sprawl; claims restating code or active checks; prohibitive prose lacking executable enforcement (**paper gates**); frontend design-doc drift (dual-source tokens, implementation wiring, or conversation logs inside `DESIGN.md`); and local harness/host leakage.
   - **ADRs, Process Sediment & Hygiene Debt**: ADR count/bytes, status/format drift, superseded/check-absorbed/feature-spec ADRs, missing `Enforcement` links, stale process plans/notes, committed build/scratch artifacts, and baseline debt totals (inventory only—defer item-level classification to Wave 3).

**Done when**: every axis returns exact file paths, byte sizes, debt counts, and concrete code/config evidence—zero vague summaries or unverified assumptions.

## 2. Present scorecard and rebuild plan

Synthesize the audit into one concise report with:

1. **Current-state scorecard**: active forge vs. live CI, false-green or missing gates, dependency/secret/dead-entrypoint flags, total agent-prose files & bytes (plus largest file and deepest ancestor chain), paper-gate count, ADR count/bytes & retirement candidates, stale plans/artifacts, and debt baseline totals.
2. **Findings by wave**: group concrete fixes into ordered waves, stating for every item across Waves 1–3: **Evidence**, **Target state**, **Fix mechanism** (and owning skill), and **Approval class** (`Mechanical` / `Policy` / `Deletion` / `Forge-side`).
3. **Execution mode choice**: ask the user to confirm approved items and choose one mode:
   - **Report only**: stop after delivering the scorecard and plan.
   - **Execute in phased waves**: run approved waves in order on a working branch.
   - **Decompose into tickets**: when work spans multiple independent PRs or sessions, first persist the approved scorecard, exact file/evidence inventory, and wave plan to `docs/plans/YYYY-MM-DD-rebuild-repo.md` so downstream tickets link a durable source instead of chat history. Scope ticketing to the active approved wave(s) as coarse PR-sized slices (leave Wave 3 debt burn-down in the plan—or at most one bounded starter batch—and keep `Forge-side` admin items in a manual checklist rather than `ready-for-agent` tickets), then hand off to `/to-tickets` (or directly to `/puquan-work` if the approved scope fits one continuous PR).

Do not write files or install tools until the user approves the plan and scope. Plan approval covers only the itemized entries; any new policy, deletion, or external action discovered during execution returns to the user for approval before edits.

## 3. Wave 1 — Restore gate authority and workflow baseline

Repair the enforcement floor before pruning prose:

1. **Align CI with the active forge**: create or repair pipelines for the actual remote platform and retire dead pipelines from prior forges. Verify runner images, runtime versions, lockfiles, and offline/mirror constraints on self-hosted CI.
2. **Eliminate false-green and fail-open checks**: switch CI and full-verification commands off working-tree diff flags that scan zero files on a clean checkout, make check scripts fail closed on parse/subprocess/config errors, fix shallow scans (non-recursive discovery or text heuristics where structural checks are needed), and wire declared but un-wired gates (dead-code, boundary, contract checks).
3. **Retire zombie scaffolding and stale config**: remove stale path-scoped ignores, outdated template/fork metadata, dead entrypoints, and zero-debt transition manifests (simplify hand-enumerated coverage lists per [`../correct/SKILL.md`](../correct/SKILL.md)).
4. **Harden hooks and baseline routing**: fix broken hook paths, keep `pre-commit` fast and `pre-push` non-redundant, and align `AGENTS.md` + `docs/agents/` (`workflow.md`, `issue-tracker.md`, `domain.md`) via [`../setup-repo/SKILL.md`](../setup-repo/SKILL.md) while purging host-specific harness dumps.
5. **Surface forge-side controls separately**: list exact branch-protection rules, required status checks, protected-path / codeowner rules (covering CI workflows and gate scripts), and merge-strategy settings for the user to apply on the forge.

Follow [`../correct/SKILL.md`](../correct/SKILL.md) for any approved new rule, tool tightening, or debt-ratchet rollout.

**Done when**: every repaired or newly wired gate has run locally with verified output, every new check was proven **red-then-green**, and CI definitions match the authoritative local commands (mark live remote CI execution `unverified-on-forge (awaiting push/PR)` until verified on the forge).

## 4. Wave 2 — Convert paper gates, prune prose, and clean ADRs

If any Wave 1 gate was deferred or unapproved, leave its corresponding prose intact and mark it `pending conversion` rather than deleting unguarded rules.

1. **Audit and convert agent prose**: follow [`../no-prose/SKILL.md`](../no-prose/SKILL.md) (Steps 1–2):
   - Convert approved paper gates (import direction, forbidden APIs, boundary allowlists, missing standard lint rules) into the weakest sufficient check—preferring types and standard linter rules over custom scripts, following [`../correct/SKILL.md`](../correct/SKILL.md) for census, proof, and rollout—then delete the replaced prose completely.
   - Fix checker bugs directly in code rather than warning agents about them in `AGENTS.md`.
   - Collapse sprawling nested instruction trees into a thin root routing layer plus only genuinely irreducible local boundaries; relax or remove meta-checks that enforce unnecessary instruction files or oversized prose budgets.
   - **Prune and migrate drifted `DESIGN.md` / frontend design docs (lossless first)**: before deleting any dated conversation-log comment or bloated section, extract every unique valid judgment, *why*, and unresolved conflict. Route each extracted item to its single owner—mechanically checkable bans to linters (commands in `package.json` / `docs/agents/workflow.md`), implementation path/class pointers to the nearest scoped `AGENTS.md`, and conditional UI judgment or named anti-patterns to `.agents/skills/product-design/SKILL.md` using [`../../frontend/learn-taste/references/product-design-seed.md`](../../frontend/learn-taste/references/product-design-seed.md) (single file first, plus an explicit trigger pointer in `AGENTS.md`). Only after migrated items are placed and `Deletion` approval is granted, delete the conversation logs, hand-copied dual-source tokens, and displaced wiring so `DESIGN.md` stays a concise cross-surface visual constitution.
2. **Clean ADRs and process sediment**: follow [`../domain-modeling/SKILL.md`](../domain-modeling/SKILL.md) (`Capture architecture decisions` — specifically `Structure first, ADR last`, `Replace or retire`, and `Keep enforcement visible`):
   - Retire approved superseded, check-absorbed, or routine feature-spec ADRs (Git retains history); split or fold inline dated amendments; normalize status headers and add `Enforcement` links to surviving ADRs; seed or align `docs/adr/README.md` and `template.md`.
   - Fold any surviving stable facts from completed plans and process docs, then delete stale process docs and unwanted committed artifacts.
3. **Prove surviving prose empirically**: whenever non-trivial agent instructions, nested instruction files, or project-local skills remain after pruning, run (or record as the explicit next gate if deferred by user) **blinded ablation** per [`../no-prose/SKILL.md`](../no-prose/SKILL.md) (Steps 3–4). Run ablation conditions in isolated throwaway directories or temporary worktrees so the delivery branch stays untouched; ask before creating any persistent commit or branch. Convert recurring failure modes into tests, types, or lints—never back into prose.

**Done when**: before/after byte totals are recorded, zero duplicate prose sits beside a newly installed check, deferred gates remain guarded (`pending conversion`), every surviving ADR names its tradeoff and enforcement, and surviving prose has either passed ablation or is explicitly flagged as pending ablation.

## 5. Wave 3 — Burn down hygiene baselines (optional / ticketable)

Address large legacy baselines without blocking Waves 1–2:

- **Test debt & non-hermetic tests**: triage oversized test-debt baselines (mock echoes, private-detail coupling, source-text introspection) and burn them down in bounded module batches via [`../test-audit/SKILL.md`](../test-audit/SKILL.md). Separate fast hermetic tests from external-dependency/integration suites—or stabilize CI service fixtures—so authoritative test suites run in CI.
- **Comment debt & blunt budgets**: replace raw comment-count budgets or bloated comment baselines with semantic cleanup (keeping exempt public API contracts and external constraints; deleting tautologies, stale comments, excuses, and guilty suppressions) via [`../comment-audit/SKILL.md`](../comment-audit/SKILL.md).
- **Graduate cleared rules**: promote zero-debt baselines to strict and delete temporary scaffolding per [`../correct/SKILL.md`](../correct/SKILL.md).

## 6. Verify and report

Run the repository's full authoritative gates covering every modified surface and review `git status` and `git diff --stat`. Report:

1. **Before / after scorecard**: live CI status (including any `unverified-on-forge` pipelines), agent-prose file count & byte delta, paper gates converted to checks (with red/green proof) vs. `pending conversion`, ADRs retired/normalized, scaffolding/plans/artifacts removed, and baseline debt delta.
2. **Verification evidence**: exact commands run and observed outcomes (explicitly listing any blocked, unrun, or `unverified-on-forge` checks).
3. **Remaining work**: pending ablation runs, persisted plan pointers ready for `/to-tickets` (or follow-up ticket IDs) for Wave 3 burn-down, and `Forge-side` admin actions kept separate from agent tickets.
