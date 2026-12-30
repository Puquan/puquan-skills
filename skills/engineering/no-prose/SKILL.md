---
name: no-prose
description: Audit agent-facing docs, skills, rules, and ADRs from a current frontier-model perspective—retire stale crutches and wrapper carriers, fix factual contradictions and rot, move enforceable rules into checks, and use opt-in targeted ablation only for disputed units.
disable-model-invocation: true
---

# No Prose

Audit agent-facing prose (`AGENTS.md`, `CLAUDE.md`, skills, rules, and architecture/ADR docs) from a **current frontier-model capability perspective**. Retire yesterday's crutches that constrain capable agents, eliminate factual contradictions and multi-source rot, move enforceable rules into code or tests, and keep only concise single-source boundaries a strong agent cannot safely infer from code.

The goal is minimal lasting maintenance and context burden with reliable engineering behavior—not maximum byte deletion. Scope defaults to the repository root, or to the directories and files the caller names.

## 1. Inventory by context tier, audit carriers, and surface rot

List every unstructured agent-facing file in scope (`AGENTS.md`, `CLAUDE.md`, `.agents/**`, `.claude/**`, `.cursor/rules/**`, skills, and architecture, spec, or ADR docs).

Group files into **four context and maintenance tiers** and record **per-tier byte sizes** (before and after edits) as an observational ledger—never sum across tiers or use byte reduction alone to decide deletion:

1. **Always-on**: root `AGENTS.md` / `CLAUDE.md` and `model-invoked` skill descriptions (paid every turn; apply the strictest bar).
2. **Path-scoped**: nested `AGENTS.md` or directory-scoped rules (loaded only inside that subtree; a few lines of high-signal local gotchas are cheap).
3. **On-demand carriers**: `user-invoked` skills and small pointer docs like `docs/agents/*` (near-zero idle context cost, but every standalone carrier pays ongoing maintenance, discovery, and drift tax).
4. **Reference, runbooks & external sources**: `docs/engineering/**`, `docs/qa/**`, low-frequency high-risk operational runbooks (incident recovery, prod deploy/rollback, irreversible ops), and non-regenerable external source artifacts (compliance forms, partner templates, raw business/legal specs). Never sentence these to deletion from 0% open rate on routine tasks; keep external sources outside always-on context and keep operational runbooks accurate and reachable.

**Audit whole carriers before auditing individual claims:**

- **Stale capability crutch**: teaches frontier models general engineering they already know (e.g., Git conflict resolution, generic TDD/refactoring choreography, rigid file-reading rituals) → **retire the entire carrier**. Never rewrite, patch, or strengthen scripts for a crutch that should not exist.
- **Redundant wrapper carrier**: a skill or guide mostly restating `Makefile` targets, CLI `--help`, or an existing authoritative runbook → **fold only the few irreducible project guardrails into that authoritative runbook or script output, then retire the wrapper carrier**. Protect the guardrail in its single source of truth, not the redundant wrapper.
- **Check-covered carrier**: its rules are already enforced by code, types, or active linters/tests → delete the carrier.

**Audit factual contradictions and rot** across surviving docs, skills, scripts, and live code: flag doc-vs-code lies (commands whose real behavior changed, renamed flags/paths, obsolete defaults) and duplicated multi-source copies drifting apart.

For surviving carriers, classify individual claims into:
- **Restates code or checks**: already expressed by code, types, scripts, or an active linter/compiler.
- **Mechanically enforceable**: can be enforced by deletion, tightened types/APIs, standard lints, or deterministic behavior tests.
- **Irreducible project boundary or gotcha**: genuinely uncheckable project-specific constraint or high-cost trap a strong agent cannot safely infer from code.

## 2. Propose disposition, then enforce, fold, fact-check, and verify reachability

For multi-file audits, present a concise **disposition plan** before bulk deletions: carriers to retire, guardrails to fold into existing authoritative runbooks/CLIs, factual contradictions/rot to fix, rules to move into checks/tests, and lean survivors by tier. Wait for user confirmation so domain exceptions are caught cheaply upfront (skip the pause only when the caller explicitly requested direct edits on a narrow target).

Then execute:

1. **Retire and deduplicate**: delete approved obsolete carriers and claims restating code, types, manifests, or active checks.
2. **Enforce via subtraction first**: convert mechanically enforceable claims by deleting dead patterns, tightening types/APIs, enabling standard lints whose diagnostics name the replacement, or adding small deterministic behavior/artifact tests—then delete the replaced prose completely. Follow [`../correct/SKILL.md`](../correct/SKILL.md) for policy approval and rollout; never build heavy custom AST/regex police scripts or freeze multi-module debt just to shorten prose. Verify every new check fails on a real violation and passes on valid code.
3. **Preserve real guardrails in one home**: keep operational, runtime, and security guardrails intact in their **single source of truth** (existing runbook, script `--help`/error output, or concise root boundary) until real enforcing code exists and passes verification; never delete them for uninspected speculative code.
4. **Compress by tier and fix factual drift**: shrink always-on root files to concise global boundaries and single-source links; keep path-scoped files to brief local gotchas; fix every confirmed doc-vs-code contradiction in surviving files against actual code and scripts.
5. **Post-deletion reachability & fail-closed check**: after deleting or moving any doc, rule, or skill, run a repo-wide reverse-reference search across code, scripts, symlinks (e.g., `.claude/skills/*`), CLI messages, CI workflows, task runners, and READMEs to fix or remove every dangling path. Verify doc/guidance checkers fail closed rather than silently exiting 0 when their targets drop to zero (retire or update obsolete checkers cleanly).

**Default stop**: finish here and report per-tier before/after byte sizes, retired carriers, folded guardrails, fixed contradictions, added checks/tests, and reachability check results. Do **not** run blinded ablation by default.

## 3. Targeted blinded ablation (opt-in for disputed units only)

Run this step **only** when the user explicitly requests ablation or when a substantial, genuinely disputed piece of surviving always-on/core prose remains after Step 2 and empirical evidence is needed:

1. **Match evidence scope to deletion scope**: evaluate one specific **disputed unit** (`with unit` vs `without unit`) using real repo task(s) that directly exercise it—never judge unrelated modules or whole-repo docs from 1–2 narrow tasks. Every unexercised file, skill, or domain is `out-of-scope` and **cannot** be pruned by this experiment.
2. **Pilot baseline and validate design before scaling**: build deterministic behavioral probe tests first (add a 3–6 criterion rubric only for subjective dimensions). Run a single pilot on the `without` baseline to check for **ceiling effects and unreachable bars**—if the baseline already leaves less headroom than the proposed decision margin (e.g., 7/8 baseline against a +2 bar), **abort or redesign** a discriminating task/probe before running full replicates.
3. **Preregister and isolate replicates**: freeze the valid decision rule, then run `k = 2–3` isolated replicates per arm on clean commits or temporary worktrees differing only in the target unit.
4. **Maintain blinding hygiene**: use organic user prompts and sanitized project-shaped names (no `eval`, `judge`, `rubric`, `benchmark`, `candidate`, or `compare` strings visible to candidates), and never ask candidates to self-report which docs or skills they followed.
5. **Audit transcripts and grade blindly**: distinguish files actually opened from files merely sitting in context and flag any cross-arm git/branch leak (if the harness exposes only final subagent summaries, record `transcript audit: unavailable (summary-only subagent)`). Strip arm labels, branch names, and commit SHAs before grading. Run deterministic probes first; for subjective dimensions, prefer a cross-vendor blinded judge with swapped A/B order across two passes (count order flips as ties; check verbosity bias; note `judge == generator` if single-vendor).

## 4. Verdict, bounded pruning, and failure encoding

1. Report the targeted scorecard: tested unit, arm medians, replicate spreads, deterministic probe pass rates, per-tier byte delta, transcript/leak audit, and every `out-of-scope` / protected item untouched by the run.
2. Assign one of four verdicts—never force a binary keep/delete on an invalid or underpowered test:
   - **Proven redundant or harmful**: delete or demote **only the tested unit**, then re-run Step 2's reverse-reference and fail-closed check.
   - **Proven helpful**: retain concisely (or convert the recurring win into a deterministic test/check).
   - **Inconclusive / Invalid** (ceiling effect, unreachable margin, gap inside replicate spread, or blinding leak): **circuit-break—stop and do not delete** based on this run.
   - **Out-of-scope / Unexercised**: leave untouched by this experiment.
3. Convert every recurring failure mode observed across replicates into a test, type, or standard lint instead of adding new prose.
