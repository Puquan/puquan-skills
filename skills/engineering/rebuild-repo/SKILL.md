---
name: rebuild-repo
description: Audit an existing repository's foundations—test harness, environment parity, CI control plane, bloated custom gates, agent prose, and ADRs—and execute an approved subtraction-first staged rebuild.
disable-model-invocation: true
---

# Rebuild Repo

Audit and rebuild an existing repository whose test harness, environment parity, CI control plane, quality gates, agent instructions, or ADRs have drifted into patch-on-patch sediment.

Use [`../setup-repo/SKILL.md`](../setup-repo/SKILL.md) when aligning a repo's minimal capability baseline without changing policies, repairing broken harnesses, or deleting records; use this skill when remediation requires fixing foundation/control-plane flaws, retiring bloated custom gates or baselines, replacing or tightening CI, converting paper gates cleanly, or retiring obsolete docs, ADRs, or scaffolding. Full remediation delegates to sibling skills in this collection (`setup-repo`, `correct`, `no-prose`, `write-adr`, `codebase-design`, `test-audit`, `comment-audit`). Both `setup-repo` and `rebuild-repo` converge on the same **capability baseline** (single executable gate entrypoint + CI parity + minimal root `AGENTS.md`, with zero mandatory `docs/agents/*` or nested prose scaffolds).

## Operating rules

- **Audit read-only first**: inspect the whole repo and present one evidenced rebuild plan before editing any file, harness, ADR, or CI workflow.
- **Question foundations, prefer subtraction**: treat existing test harnesses, parallel environment scripts, custom police scripts, and legacy baselines as suspects—never as fixed premises to patch on top of. Delete dead mechanisms and bloated checkers before adding new checks.
- **Respect the business-code boundary**: fix infrastructure and verification foundations (test harness isolation/auth, environment parity, CI control plane, gate subtraction) inside Wave 1 when approved; when root causes sit inside business production architecture (e.g., global singletons forcing heavy mocks), surface them as top-level **Architectural Prerequisites** for separate tasks rather than mutating business architecture inline or papering over them with static checks.
- **Approval classes**: tag every planned item as `Mechanical` (broken links, dead CI configs, stale path ignores, secret-exposure reports), `Foundation` (test harness auth/isolation fixes, Prod/Local/CI parity, control-plane closure), `Policy` (new or stricter standard checks, native transitions, gate removals), `Deletion` (retiring custom police scripts, baselines, ADRs, plans, scaffolding, or prose), or `Forge-side` (branch protection, required checks, protected control-plane paths, merge rules).
- **Single source of truth**: delegate each remediation domain to its owning sibling skill instead of inventing parallel rules.
- **Guardrail continuity**: keep operational, runtime, privacy, and security guardrails intact until enforcing code or checks exist and pass verification.
- **Language preservation**: keep each edited document in the repository's established documentation language rather than translating docs as a rebuild side effect.
- **Never self-approve external side effects**: do not push, commit, rewrite Git history, or mutate forge branch-protection or merge settings unless explicitly instructed.

## 1. Scope and forensic audit

Resolve scope from the user's request (default: full repository root) and run a read-only forensic pass using [`AUDIT-CATALOG.md`](./AUDIT-CATALOG.md).

Inspect Git state first (`git status --short`, current branch, remotes, active hooks, CI directories) and preserve unrelated dirty work. Run the audit in two dependency-ordered stages (using read-only subagents when available, passing each only its section of `AUDIT-CATALOG.md`):

1. **Stage 1a — Foundations, Control Plane & Gates (run first)**: test harness auth/tenant/isolation reality and test pyramid balance, Prod/Local/CI runtime & initialization parity plus drifted manual lists, CI control-plane closure (configs, baselines, shared harnesses, closed directory discovery) and workflow least privilege, forge vs. CI alignment, false-green or fail-open checks, **custom-checker & legacy-baseline bloat**, dependency/environment drift, broken hooks, dead entrypoints, committed secrets, stale path ignores, and zombie transition scaffolding. Output an **active-check & foundation inventory** listing what actually runs and fails closed, what foundation flaws undermine verification, what custom gates/baselines are liabilities, and any business **Architectural Prerequisites** blocking safe cleanup.
2. **Stage 1b — Run in parallel after Stage 1a**, injecting the **active-check & foundation inventory** into both prompts:
   - **Agent Prose & Paper Gates**: byte/file inventory of every `AGENTS.md`, `CLAUDE.md`, rule/skill directory, `docs/agents/**`, `DESIGN.md` (anywhere in the repo), and architecture/standards docs; nested sprawl; claims restating code or active checks; prohibitive prose lacking executable enforcement (**paper gates**, tagged by whether deletion/types/standard tools suffice or an architectural prerequisite blocks them); frontend design-doc drift (dual-source tokens, implementation wiring, or conversation logs inside `DESIGN.md`); and local harness/host leakage.
   - **ADRs, Process Sediment & Localized Hygiene Debt**: ADR count/bytes, status/format drift, superseded/check-absorbed/feature-spec ADRs, missing `Enforcement` links, stale process plans/notes, committed build/scratch artifacts, and localized test/comment debt totals (inventory only—defer per-item diagnosis and cleanup to Wave 3).

**Done when**: every axis returns exact file paths, byte sizes, custom-checker/baseline footprints, and concrete code/config/command evidence—zero vague summaries or unverified assumptions.

## 2. Present scorecard and rebuild plan

Synthesize the audit into one concise report with:

1. **Current-state scorecard (foundations first)**:
   - **Foundations & Architectural Prerequisites**: test harness auth/isolation flaws, test pyramid inversion, Prod/Local/CI parity & manual-list drift, CI control-plane gaps & workflow privilege issues, and business **Architectural Prerequisites** that must be solved before adding checks or rewriting tests.
   - **Gate health & subtraction targets**: active forge vs. live CI, false-green/fail-open gates, dependency/secret/dead-entrypoint flags, plus custom police-script LOC (including checker tests) and stagnant baseline totals flagged for retirement.
   - **Prose, ADRs & sediment**: total agent-prose files & bytes (largest file and deepest ancestor chain), paper-gate count, ADR count/bytes & retirement candidates, stale plans/artifacts, and localized test/comment debt totals.
2. **Findings by wave**: group concrete fixes into ordered waves, stating for every item across Waves 1–3: **Evidence**, **Target state**, **Fix mechanism** (and owning skill), and **Approval class** (`Mechanical` / `Foundation` / `Policy` / `Deletion` / `Forge-side`). Keep business **Architectural Prerequisites** in a dedicated top callout before Wave 1 so they are never hidden inside patch work.
3. **Execution mode choice**: ask the user to confirm approved items and choose one mode:
   - **Report only**: stop after delivering the scorecard and plan.
   - **Execute in phased waves**: run approved waves in order on a working branch.
   - **Decompose into tickets**: when work spans multiple independent PRs or sessions, first persist the approved scorecard, exact file/evidence inventory, architectural prerequisites, and wave plan to `docs/plans/YYYY-MM-DD-rebuild-repo.md` so downstream tickets link a durable source instead of chat history. Scope ticketing to prerequisites and the active approved wave(s) as coarse PR-sized slices (leave Wave 3 bounded cleanup in the plan—or at most one bounded starter batch—and keep `Forge-side` admin items in a manual checklist rather than `ready-for-agent` tickets), then hand off to `/to-tickets` (or directly to `/puquan-work` if the approved scope fits one continuous PR).

Do not write files or install tools until the user approves the plan and scope. Plan approval covers only the itemized entries; any new policy, deletion, or external action discovered during execution returns to the user for approval before edits.

## 3. Wave 1 — Repair foundations, close control plane, and subtract bloated gates

Make verification trustworthy and lean before touching prose:

1. **Repair test harness & environment foundations**: fix auth/tenant bypasses and state/dev-environment leaks in shared test harnesses; converge parallel Prod/Local/CI startup, migration, seed, and reset paths onto one source of truth; replace drifted hand-maintained cleanup/policy lists with schema or system metadata where feasible. When an Axis 1 finding requires refactoring business production architecture (e.g., breaking global singletons), keep it split out as a separate prerequisite task (using [`../codebase-design/SKILL.md`](../codebase-design/SKILL.md)) and **do not paper over it with static police checks or baselines**.
2. **Align CI, close the control plane & enforce least privilege**: create or repair pipelines for the actual remote platform and retire dead pipelines from prior forges; verify runner images, runtime versions, lockfiles, and offline/mirror constraints on self-hosted CI; ensure directory/package discovery is closed by default so new modules cannot bypass gates; restrict workflow token `permissions` and fork PR secret exposure.
3. **Eliminate false-green checks & subtract bloated gates**: switch CI and full-verification commands off working-tree diff flags that scan zero files on a clean checkout, make check scripts fail closed on parse/subprocess/config errors, fix shallow scans, wire declared but un-wired standard gates, and **delete approved low-ROI custom police scripts, their self-tests, stagnant baselines, dead entrypoints, stale ignores, and zombie scaffolding** per [`../correct/SKILL.md`](../correct/SKILL.md).
4. **Harden hooks and converge baseline**: fix broken hook paths, keep `pre-commit` fast and `pre-push` non-redundant, purge host-specific harness dumps, and align the minimal root `AGENTS.md` + executable gate entrypoint via [`../setup-repo/SKILL.md`](../setup-repo/SKILL.md) without recreating or preserving redundant `docs/agents/*` prose scaffolds.
5. **Surface forge-side controls separately**: list exact branch-protection rules, required status checks, merge-strategy settings, and protected-path / codeowner rules covering the **entire control plane** (CI workflows, gate scripts, linter/type configs, transition/allowlist files, and shared test harnesses) for the user to apply on the forge.

Follow [`../correct/SKILL.md`](../correct/SKILL.md) for any approved new standard check, native transition, or gate removal. Never introduce custom count ratchets.

**Done when**: every repaired foundation and gate has run locally with verified output, **empirical red-then-green proof** confirms critical controls actually catch breakage (e.g., breaking a permission/isolation check fails the test, adding an unregistered file or weakening a control-plane check fails the gate, and fault injection on critical modules goes red), and CI definitions match the authoritative local commands (mark live remote CI execution `unverified-on-forge (awaiting push/PR)` until verified on the forge).

## 4. Wave 2 — Convert paper gates (subtraction-first), prune prose, and clean ADRs

If any Wave 1 foundation or gate was deferred or unapproved—or if a rule is blocked by an unresolved business **Architectural Prerequisite**—leave its minimal prose guardrail intact and mark it `pending conversion` or `blocked by architectural prerequisite` rather than deleting unguarded rules or manufacturing a custom police script.

1. **Audit and convert agent prose**: follow [`../no-prose/SKILL.md`](../no-prose/SKILL.md) (Steps 1–2) and [`../correct/SKILL.md`](../correct/SKILL.md):
   - Resolve approved paper gates through **subtraction first**: delete dead patterns, tighten types/seams, or enable standard linter rules—then delete the replaced prose completely. Never write heavy custom AST/regex police scripts or freeze multi-module debt just to shorten `AGENTS.md`.
   - Fix checker bugs directly in code rather than warning agents about them in `AGENTS.md`.
   - Collapse sprawling nested instruction trees into a thin root routing layer plus only genuinely irreducible local boundaries; relax or remove meta-checks that enforce unnecessary instruction files or oversized prose budgets.
   - **Prune and migrate drifted `DESIGN.md` / frontend design docs (lossless first)**: before deleting any dated conversation-log comment or bloated section, extract every unique valid judgment, *why*, and unresolved conflict. Route each extracted item to its single owner—mechanically checkable bans to linters (commands in `package.json` / task runner), implementation path/class pointers to the nearest scoped `AGENTS.md` (only when a real local boundary needs it), and conditional UI judgment or named anti-patterns to `.agents/skills/product-design/SKILL.md` using [`../../frontend/learn-taste/references/product-design-seed.md`](../../frontend/learn-taste/references/product-design-seed.md) (single file first, plus an explicit trigger pointer in `AGENTS.md`). Only after migrated items are placed and `Deletion` approval is granted, delete the conversation logs, hand-copied dual-source tokens, and displaced wiring so `DESIGN.md` stays a concise cross-surface visual constitution.
2. **Clean ADRs and process sediment**: follow [`../write-adr/SKILL.md`](../write-adr/SKILL.md) (`Structure first, ADR last` and `Keep enforcement visible, replace or retire`):
   - Retire approved superseded, check-absorbed, or routine feature-spec ADRs (Git retains history); split or fold inline dated amendments; normalize status headers and add `Enforcement` links to surviving ADRs (do not pre-scaffold empty `docs/adr/README.md` or `template.md` when zero ADRs survive).
   - Fold any surviving stable facts from completed plans and incremental PRDs into tests/code, then delete stale process docs (`docs/plans/**`, superseded PRDs) and unwanted committed artifacts—keeping low-frequency operational runbooks and non-regenerable external source artifacts (e.g., compliance forms or raw partner specs) reachable outside always-on agent context.
3. **Prove surviving prose empirically (and verify post-deletion reachability)**: whenever non-trivial agent instructions, nested instruction files, or project-local skills remain after pruning, run (or record as the explicit next gate if deferred by user) **blinded ablation** per [`../no-prose/SKILL.md`](../no-prose/SKILL.md) (Steps 3–4), including repo-wide reverse-reference checks and fail-closed doc-checker verification after any deletion. Run ablation conditions in isolated throwaway directories or temporary worktrees so the delivery branch stays untouched; ask before creating any persistent commit or branch. Convert recurring failure modes into deletion, tests, types, or standard lints—never back into prose or bloated police scripts.
4. **Optional cold-start spot-check**: only when substantial domain or architecture docs were retired and the user wants direct cold-start confidence, run 1–2 representative real tasks in a fresh context (zero chat/PR history) to spot-check business correctness, scope discipline (no unrequested edits to adjacent systems), and retrieval cost (high file-chasing cost points to a `codebase-design` boundary opportunity, not more prose). Keep this opt-in rather than a mandatory gate.

**Done when**: before/after byte totals are recorded, zero duplicate prose sits beside a newly installed check, deferred or prerequisite-blocked gates remain guarded, zero dangling references or fail-open zero-doc checkers remain after deletions, every surviving ADR names its tradeoff and enforcement, and surviving prose has either passed ablation or is explicitly flagged as pending ablation.

## 5. Wave 3 — Bounded test & comment cleanup (optional / ticketable)

Run only after relevant Wave 1 foundations (and any blocking business Architectural Prerequisites) are resolved:

- **Low-signal tests & inverted suites**: diagnose and clean bounded module batches via [`../test-audit/SKILL.md`](../test-audit/SKILL.md) (delete tautologies and dead skeletons; rewrite sole change detectors through public seams; shift critical coverage toward real-dependency behavior tests).
- **Comment rot & guilty suppressions**: diagnose and clean bounded batches via [`../comment-audit/SKILL.md`](../comment-audit/SKILL.md) (keeping exempt public API contracts and external constraints; deleting tautologies, stale comments, excuses, and guilty suppressions).
- **Retire cleared transition scaffolding**: remove zero-debt native transition entries and temporary scaffolding per [`../correct/SKILL.md`](../correct/SKILL.md).

## 6. Verify and report

Run the repository's full authoritative gates covering every modified surface and review `git status` and `git diff --stat`. Report:

1. **Before / after scorecard**: foundation/harness/parity fixes, control-plane & least-privilege closures, live CI status (including any `unverified-on-forge` pipelines), custom police scripts & legacy baselines retired (net lines/files removed), agent-prose file count & byte delta, paper gates resolved vs. `pending conversion` / `blocked by architectural prerequisite`, ADRs retired/normalized, and scaffolding/plans/artifacts removed.
2. **Empirical verification evidence**: exact commands run, observed red-then-green fault-injection / isolation / control-plane probes, post-deletion reverse-reference check results, any optional cold-start spot-check results, and any blocked, unrun, or `unverified-on-forge` checks.
3. **Remaining work**: unresolved business **Architectural Prerequisites** (with pointers to `codebase-design` or persisted plan/tickets), pending ablation runs, Wave 3 bounded cleanup batches, and `Forge-side` admin actions kept separate from agent tickets.
