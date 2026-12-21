---
name: no-prose
description: Audit agent-facing prose and architecture/ADR docs, replace enforceable rules with executable checks, protect low-frequency runbooks and external sources, and prune surviving text by blinded ablation.
disable-model-invocation: true
---

# No Prose

Audit unstructured agent-facing text in scope, replace mechanically enforceable rules with executable code, types, lints, or tests, and keep only prose that earns its context under blinded ablation.

Scope defaults to the repository root, or to the directories and files the caller names.

## 1. Inventory, separate knowledge roles, and classify

List every unstructured agent-facing file in scope, including `AGENTS.md`, `CLAUDE.md`, `.agents/**`, `.cursor/rules/**`, skills, and architecture, spec, or ADR docs. For multi-file audits, record each file's byte size and total bytes before and after edits.

First separate files by **knowledge role** before pruning or running routine-task ablation:

- **Routine agent guidance** (always-on instructions, workflow/routing docs, rules, skills, internal specs/ADRs): classify and evaluate below.
- **Low-frequency high-risk operational runbooks** (incident recovery, production deploy/rollback, irreversible ops) and **non-regenerable external source artifacts** (compliance forms, partner templates, raw legal/business specs): **do not sentence these to deletion solely from 0% open rate on routine coding tasks.** Keep external source artifacts outside always-on agent context; keep critical operational guidance reachable (either inline inside the owning script's `--help`/error output or in a clearly scoped non-default runbook path).

For routine agent guidance, classify each individual claim—not just whole files—into one of three buckets:

- **Restates code or checks**: already expressed by code, types, scripts, or an active linter/compiler.
- **Mechanically enforceable**: can be enforced by types, typed APIs, lints whose diagnostics name the replacement, or behavior tests.
- **Irreducible judgment call**: genuinely cannot be checked by tooling.

## 2. Enforce first, delete dead prose, and verify reachability

1. Delete claims that restate code, types, package scripts, or rules an active linter or compiler already enforces.
2. Convert mechanically enforceable claims in scope by **preferring subtraction over custom checkers**: delete dead patterns, tighten types or APIs, or enable standard linter rules whose diagnostics name the replacement, then delete the replaced prose completely—never leave duplicate prose beside the check. Follow [`../correct/SKILL.md`](../correct/SKILL.md) for policy approval, subtraction-first mechanism choice, and rollout; never build heavy custom AST/regex police scripts or freeze multi-module debt just to shorten prose (escalate the underlying seam or keep a minimal guardrail until the seam is fixed). Verify every new check fails on a real violation and passes on valid code.
3. Preserve operational, runtime, and security guardrails until real enforcing code exists and passes verification; never delete them for a speculative sketch of code you did not inspect or edit.
4. Shrink always-on root files (`AGENTS.md`, `CLAUDE.md`) to concise survivors checks cannot catch. Move task-specific judgment calls into on-demand skills or path-scoped rules instead of always-on root files.
5. **Post-deletion reachability & fail-closed check**: after deleting any document, rule, or skill, run a repo-wide reverse-reference search across code, scripts, CLI error messages, CI workflows, task runners, and READMEs to fix or remove every dangling path reference. Verify that any doc or guidance checker fails closed rather than silently exiting 0 when its target document count drops to zero (retire or update obsolete checkers cleanly).

If zero routine prose survives Step 2—or if you are reviewing a single short file whose only survivors are concise unencodable operational or policy guardrails—stop here and reply concisely without adding an ablation section or byte-count ceremony. When the caller asked for a multi-file audit only, close with a brief pointer to Step 3 for the surviving prose instead of padding the reply with an unrun plan.

## 3. Run a blinded ablation eval on surviving prose

Run this step whenever non-trivial routine prose remains to justify:

1. **Frame and preregister**: pick 1–2 representative real tasks from the repository with deterministic behavioral probe tests (add a 3–6 criterion rubric only for subjective dimensions). Freeze the prune rule before running—for example, drop the larger text set unless its median beats the smaller set by at least 2 points with zero probe regressions.
2. **Isolate 3 replicates per condition** on clean commits differing only in the text under test:
   - **Condition A**: full current instructions, docs, and skills.
   - **Condition B**: domain-only instructions.
   - **Condition C**: minimal root instructions only, with zero extra docs or skills.
3. **Maintain blinding hygiene**: write organic user prompts and sanitized project-shaped names (no `eval`, `judge`, `rubric`, `benchmark`, `candidate`, or `compare` strings visible to candidates), and never ask candidates to self-report which docs or skills they followed.
4. **Audit raw transcripts**: distinguish files the agent actually opened from files merely sitting in system context, and flag any cross-condition read of git history, sibling branches, or other runs. If the active harness exposes only final subagent summaries with no raw tool/file trace, judge from observable artifact shape and record `transcript audit: unavailable (summary-only subagent)` in the report.
5. **Grade blinded artifacts**: strip branch names, commit SHAs, and agent notes before grading. Run deterministic probe tests first; when subjective scoring is needed, prefer a blinded judge model from another vendor, swapping A/B order across two passes (counting order flips as ties) and checking for verbosity bias. If no second vendor is available, fall back to a fresh-context same-model judge with mandatory swapped-order A/B two-pass judging and note `judge == generator` as a limitation in the scorecard.

## 4. Report, prune by the rule, and encode failures

1. Report the scorecard across Conditions A, B, and C with medians, replicate spreads, probe pass rates, and byte sizes before and after.
2. List every doc, ADR, and skill that was never opened, every leak or blinding defect found in transcripts or artifacts, every protected low-frequency runbook or external source kept outside routine ablation, and every case where extra text helped or hurt.
3. Delete every routine doc, rule, ADR, or skill that fails the pre-registered prune rule. Never rationalize keeping routine prose that missed the bar. Re-run the Step 2 post-deletion reverse-reference and fail-closed gate check after pruning.
4. Convert every recurring failure mode seen across replicates into a test, type, or lint instead of adding new prose.
