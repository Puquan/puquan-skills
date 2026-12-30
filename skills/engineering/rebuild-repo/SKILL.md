---
name: rebuild-repo
description: Audit an existing repository from a current frontier-model perspective—test harness, environment parity, CI control plane, bloated custom gates, stale AI crutches, contradicting docs, and ADRs—and execute an approved subtraction-first staged rebuild.
disable-model-invocation: true
---

# Rebuild Repo

Audit and rebuild an existing repository whose test harness, environment parity, CI control plane, quality gates, agent instructions, skills, or ADRs have accumulated yesterday's AI-coding crutches, contradicting docs, and patch-on-patch sediment. Judge existing scaffolding from a **current frontier-model capability perspective**: remove obsolete guardrails that constrain capable agents and repair real foundations instead.

Use [`../setup-repo/SKILL.md`](../setup-repo/SKILL.md) when aligning a repo's minimal capability baseline without changing policies, repairing broken harnesses, or deleting records; use this skill when remediation requires fixing foundation/control-plane flaws, retiring bloated custom gates or baselines, replacing or tightening CI, converting paper gates cleanly, or retiring obsolete docs, ADRs, or scaffolding. Full remediation delegates to sibling skills in this collection (`setup-repo`, `correct`, `no-prose`, `write-adr`, `test-audit`, `comment-audit`). Both `setup-repo` and `rebuild-repo` converge on the same **capability baseline** (single executable gate entrypoint + CI parity + minimal root `AGENTS.md`, with zero mandatory `docs/agents/*` or nested prose scaffolds).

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

1. **Stage 1a — Foundations, Control Plane & Gates (run first)**: run Axis 1 of `AUDIT-CATALOG.md` and output an **active-check & foundation inventory** listing what actually runs and fails closed, what harness/parity/control-plane flaws undermine verification, what custom gates or stagnant baselines are liabilities, and any business **Architectural Prerequisites** blocking safe cleanup.
2. **Stage 1b — Run in parallel after Stage 1a**, injecting the **active-check & foundation inventory** into both prompts:
   - **Agent Prose, Carriers & Contradictions** (Axis 2): per-tier byte/file inventory, obsolete carriers (stale capability crutches, redundant CLI/runbook wrappers), doc-vs-code contradictions/rot, paper gates (tagged by fix path or prerequisite), `DESIGN.md` drift, and host/harness leakage.
   - **ADRs, Process Sediment & Localized Hygiene Debt** (Axis 3): ADR count/bytes and rot candidates, stale process plans/artifacts, and localized test/comment debt totals (inventory only—defer per-item cleanup to Wave 3).

**Done when**: every axis returns exact file paths, byte sizes, custom-checker/baseline footprints, and concrete code/config/command evidence—zero vague summaries or unverified assumptions.

## 2. Present scorecard and rebuild plan

Synthesize the audit into one concise report with:

1. **Current-state scorecard (foundations first)**:
   - **Foundations & Architectural Prerequisites**: test harness auth/isolation flaws, test pyramid inversion, Prod/Local/CI parity & manual-list drift, CI control-plane gaps & workflow privilege issues, and business **Architectural Prerequisites** that must be solved before adding checks or rewriting tests.
   - **Gate health & subtraction targets**: active forge vs. live CI, false-green/fail-open gates, dependency/secret/dead-entrypoint flags, plus custom police-script LOC (including checker tests) and stagnant baseline totals flagged for retirement.
   - **Prose, carriers, ADRs & sediment**: per-tier agent-prose files & bytes (always-on root, deepest ancestor chain, on-demand skills/docs), obsolete carriers to retire, doc-vs-code factual contradictions, paper-gate count, ADR count/bytes & retirement candidates, stale plans/artifacts, and localized test/comment debt totals.
2. **Findings by wave**: group concrete fixes into ordered waves, stating for every item across Waves 1–3: **Evidence**, **Target state**, **Fix mechanism** (and owning skill), and **Approval class** (`Mechanical` / `Foundation` / `Policy` / `Deletion` / `Forge-side`). Keep business **Architectural Prerequisites** in a dedicated top callout before Wave 1 so they are never hidden inside patch work.
3. **Execution mode choice**: ask the user to confirm approved items and choose one mode:
   - **Report only**: stop after delivering the scorecard and plan.
   - **Execute in phased waves**: run approved waves in order on a working branch.
   - **Decompose into issues / multi-PR waves**: when work spans multiple independent PRs or sessions, group prerequisites and approved waves into coarse PR-sized issues on the repo's tracker (keep Wave 3 bounded cleanup deferred to a follow-up batch, and keep `Forge-side` admin items in a manual checklist rather than agent issues).

Do not write files or install tools until the user approves the plan and scope. Plan approval covers only the itemized entries; any new policy, deletion, or external action discovered during execution returns to the user for approval before edits.

## 3. Wave 1 — Repair foundations, close control plane, and subtract bloated gates

Make verification trustworthy and lean before touching prose:

1. **Repair test harness & environment foundations**: fix auth/tenant bypasses and state/dev-environment leaks in shared test harnesses; converge parallel Prod/Local/CI startup, migration, seed, and reset paths onto one source of truth; replace drifted hand-maintained cleanup/policy lists with schema or system metadata where feasible. When an Axis 1 finding requires refactoring business production architecture (e.g., breaking global singletons), keep it split out as a separate prerequisite task and **do not paper over it with static police checks or baselines**.
2. **Align CI, close the control plane & enforce least privilege**: create or repair pipelines for the actual remote platform and retire dead pipelines from prior forges; verify runner images, runtime versions, lockfiles, and offline/mirror constraints on self-hosted CI; ensure directory/package discovery is closed by default so new modules cannot bypass gates; restrict workflow token `permissions` and fork PR secret exposure.
3. **Eliminate false-green checks & subtract bloated gates**: switch CI and full-verification commands off working-tree diff flags that scan zero files on a clean checkout, make check scripts fail closed on parse/subprocess/config errors, fix shallow scans, wire declared but un-wired standard gates, and **delete approved low-ROI custom police scripts, their self-tests, stagnant baselines, dead entrypoints, stale ignores, and zombie scaffolding** per [`../correct/SKILL.md`](../correct/SKILL.md).
4. **Harden hooks and converge baseline**: fix broken hook paths, keep `pre-commit` fast and `pre-push` non-redundant, purge host-specific harness dumps, and align the minimal root `AGENTS.md` + executable gate entrypoint via [`../setup-repo/SKILL.md`](../setup-repo/SKILL.md) without recreating or preserving redundant `docs/agents/*` prose scaffolds.
5. **Surface forge-side controls separately**: list exact branch-protection rules, required status checks, merge-strategy settings, and protected-path / codeowner rules covering the **entire control plane** (CI workflows, gate scripts, linter/type configs, transition/allowlist files, and shared test harnesses) for the user to apply on the forge.

Follow [`../correct/SKILL.md`](../correct/SKILL.md) for any approved new standard check, native transition, or gate removal. Never introduce custom count ratchets.

**Done when**: every repaired foundation and gate has run locally with verified output, **empirical red-then-green proof** confirms critical controls actually catch breakage (e.g., breaking a permission/isolation check fails the test, adding an unregistered file or weakening a control-plane check fails the gate, and fault injection on critical modules goes red), and CI definitions match the authoritative local commands (mark live remote CI execution `unverified-on-forge (awaiting push/PR)` until verified on the forge).

## 4. Wave 2 — Convert paper gates (subtraction-first), prune prose, and clean ADRs

If any Wave 1 foundation or gate was deferred or unapproved—or if a rule is blocked by an unresolved business **Architectural Prerequisite**—leave its minimal prose guardrail intact and mark it `pending conversion` or `blocked by architectural prerequisite` rather than deleting unguarded rules or manufacturing a custom police script.

1. **Audit carriers, fix contradictions, and convert paper gates**: delegate to [`../no-prose/SKILL.md`](../no-prose/SKILL.md) (Steps 1–2) and [`../correct/SKILL.md`](../correct/SKILL.md)—retire stale crutches and wrapper skills first (folding irreducible guardrails into existing runbooks/CLIs), fix doc-vs-code contradictions against live code, convert approved paper gates subtraction-first (never building heavy custom police scripts or freezing multi-module debt), fix checker bugs in code rather than warning in `AGENTS.md`, and remove meta-checks that enforce unnecessary nested prose.
   - **Prune and migrate drifted `DESIGN.md` (lossless first)**: extract unique valid judgments, *why*, and unresolved conflicts before deleting conversation-log comments or bloated sections; route bans to linters, implementation pointers to scoped `AGENTS.md` only where needed, and conditional UI judgment to `.agents/skills/product-design/SKILL.md` via [`../../frontend/learn-taste/references/product-design-seed.md`](../../frontend/learn-taste/references/product-design-seed.md) (with an `AGENTS.md` pointer). Only after migration and `Deletion` approval, delete conversation logs, dual-source tokens, and displaced wiring.
2. **Clean ADRs and process sediment**: delegate to [`../write-adr/SKILL.md`](../write-adr/SKILL.md)—retire superseded, check-absorbed, or feature-spec ADRs, fold inline amendments, add `Enforcement` links (no empty `docs/adr/` scaffolds), fold stable facts from completed plans/PRDs into tests/code, and delete stale plans/artifacts while keeping low-frequency operational runbooks and external source artifacts reachable outside always-on context.
3. **Verify post-deletion reachability & opt-in targeted ablation**: run `no-prose` Step 2's repo-wide reverse-reference check (including `.claude/skills/*` symlinks) and fail-closed doc-checker verification after any deletion or fold. Do **not** run repo-wide ablation by default; invoke [`../no-prose/SKILL.md`](../no-prose/SKILL.md) Steps 3–4 **only** when a substantial core prose unit remains genuinely disputed or the user asks for empirical proof (run in throwaway directories/worktrees so the delivery branch stays untouched).
4. **Optional cold-start spot-check**: only when substantial domain/architecture docs were retired and the user wants direct confidence, run 1–2 real tasks in a fresh context to spot-check correctness, scope discipline, and retrieval cost (high file-chasing signals a module-boundary cleanup opportunity, not more prose).

**Done when**: per-tier before/after byte totals are recorded, approved obsolete carriers and confirmed doc-vs-code contradictions are resolved, zero duplicate prose sits beside a newly installed check, deferred or prerequisite-blocked gates remain guarded, zero dangling references or fail-open zero-doc checkers remain after deletions, every surviving ADR names its tradeoff and enforcement, and any opt-in targeted ablation verdicts (if run) are recorded.

## 5. Wave 3 — Bounded test & comment cleanup (optional / ticketable)

Run only after relevant Wave 1 foundations (and any blocking business Architectural Prerequisites) are resolved:

- **Low-signal tests & inverted suites**: diagnose and clean bounded module batches via [`../test-audit/SKILL.md`](../test-audit/SKILL.md) (delete tautologies and dead skeletons; rewrite sole change detectors through public seams; shift critical coverage toward real-dependency behavior tests).
- **Comment rot & guilty suppressions**: diagnose and clean bounded batches via [`../comment-audit/SKILL.md`](../comment-audit/SKILL.md) (keeping exempt public API contracts and external constraints; deleting tautologies, stale comments, excuses, and guilty suppressions).
- **Retire cleared transition scaffolding**: remove zero-debt native transition entries and temporary scaffolding per [`../correct/SKILL.md`](../correct/SKILL.md).

## 6. Verify and report

Run the repository's full authoritative gates covering every modified surface and review `git status` and `git diff --stat`. Report:

1. **Before / after scorecard**: foundation/harness/parity fixes, control-plane & least-privilege closures, live CI status (including any `unverified-on-forge` pipelines), custom police scripts & legacy baselines retired (net lines/files removed), per-tier agent-prose file count & byte delta, obsolete carriers retired & doc-vs-code contradictions fixed, paper gates resolved vs. `pending conversion` / `blocked by architectural prerequisite`, ADRs retired/normalized, and scaffolding/plans/artifacts removed.
2. **Empirical verification evidence**: exact commands run, observed red-then-green fault-injection / isolation / control-plane probes, post-deletion reverse-reference check results, any opt-in targeted ablation or cold-start spot-check results, and any blocked, unrun, or `unverified-on-forge` checks.
3. **Remaining work**: unresolved business **Architectural Prerequisites** (with concrete module/issue pointers), any opt-in targeted ablation candidates for disputed core prose, Wave 3 bounded cleanup batches, and `Forge-side` admin actions kept separate from agent issues.
