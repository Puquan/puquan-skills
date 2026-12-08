---
name: puquan-work
description: Execute an issue (#123 / URL), multiple tickets (#133 #144), a docs/plans/ file, or a chat brief end-to-end with Vertical-Slice TDD and mandatory code-review.
disable-model-invocation: true
---

# Puquan Work

Execute concrete engineering work from any structured entry point through local verification and review. Never negotiate away settled requirements; surface real blockers explicitly.

## Step 1: Input Triage & Workspace Safety

1. **Resolve the input**:
   - **Single or multiple Issues (`#133`, `#144`, or tracker issue URLs)**: fetch each issue's full body and comments via `docs/agents/issue-tracker.md` (falling back to the detected tracker CLI such as `tea`, `gh`, `glab`, Linear, or local ticket files; if the required tracker CLI is missing from `PATH`, ask the user whether to help install it). Also read any linked `docs/plans/*.md` or parent issue for context, and inspect both native blocking dependencies and `Blocked by` edges.
   - **Durable Plan (`docs/plans/*.md`)**: read the plan and extract its Vertical-Slice Task Units and dependency edges.
   - **Chat brief / direct prompt**: use the agreed scope from conversation without re-planning.
2. **Branch safety**: check `git status` and current branch. Never write directly on the default branch (`main`/`master`) unless the user explicitly directed that in this session; create or switch to a feature/integration branch. Do not absorb unrelated pre-existing dirty files into your commits.

## Step 2: Pick Execution Mode (Adaptive)

- **Inline Mode** (single issue, small task, or strictly sequential chain): execute directly on the feature branch slice by slice using the **Vertical-Slice TDD Loop** below.
- **Parallel Worktree Mode** (multiple independent issues such as `/puquan-work #133 #144`, or a multi-unit plan with an open parallel frontier):
  1. Create an **integration branch** (and optionally push it and open a draft PR via the tracker's PR commands once the first unit merges if the repo closes work via PRs).
  2. Delegate all hands-on work—including debugging and post-review fixes—to fresh-context subagents so the coordinator stays sparse.
  3. Maintain the dependency frontier: for each unblocked unit/ticket, spawn a fresh-context **implementer subagent** in its own isolated `git worktree` / branch based on the integration branch. Pass sparse context pointers (issue/plan path, `GLOSSARY.md`/ADRs, prior relevant commits) plus the **Vertical-Slice TDD Loop** below.
  4. As each implementer finishes, merge its branch into the integration branch (resolving conflicts cleanly) and unblock downstream frontier tickets until every ticket is complete.
  5. Clean up all temporary implementer worktrees at the end.

## Vertical-Slice TDD Loop (Applies to Every Unit)

- **Surface plan or ADR conflicts**: when implementation reveals a constraint that contradicts the agreed plan or an existing accepted ADR, stop and surface the conflict rather than silently drifting.
- **Escalate repeated mistakes**: when the same mistake class appears in at least two independent work units, commits, PRs, or sessions, call the Skill tool with `correct` for read-only, non-blocking diagnosis. Retries within this task do not qualify. Continue the business delivery without changing lint, baselines, CI, or policy; implement accepted hardening only through an explicit `/correct` request or confirmed separate unit, and keep new rules as proposals.
- **Test at public seams**: identify the public interface / seam first (consult `codebase-design` if module boundaries are unclear) and follow `GLOSSARY.md` / ADRs. Every test must pass the two-edit bar in [`../test-audit/SKILL.md`](../test-audit/SKILL.md): fail when observable behavior breaks, survive when internals change.
- **One vertical slice at a time (Red -> Green)**: write one focused failing test with expected values derived from the spec/issue (not recomputed by code under test), confirm it fails for the right reason, then write the minimal implementation to turn it green. Run the repo's fast inner-loop / targeted test command while iterating on a slice; never batch horizontal tests up front.
- **Prefer no test over a bad test**: if a behavior cannot be unit-tested without brittle mocks or heavy harness churn, skip adding a bad test and run the closest executable verification (integration test, CLI/script repro, browser check) and record before/after evidence.
- **Zero comment rot**: follow [`../comment-audit/SKILL.md`](../comment-audit/SKILL.md) exemptions; never leave tautologies, workaround excuses, or unverified lint/type suppressions.
- **Scoped commits**: commit only files owned by the completed unit (`git add <owned-files>`), never blind `git add -A` when unrelated changes exist.

## Step 3: Quality Gate & Delivery

1. Run the repo's full verification gates (configured in `docs/agents/workflow.md`: test suite, typecheck, linter, and build if applicable) on the full branch changes.
2. Run `code-review` against the base branch (its Standards axis automatically loads [`../comment-audit/SKILL.md`](../comment-audit/SKILL.md), [`../test-audit/SKILL.md`](../test-audit/SKILL.md), and [`../no-prose/SKILL.md`](../no-prose/SKILL.md) static rules when those surfaces changed). Fix all verified issues (in Parallel Worktree Mode, delegate fixes to a single fresh implementer subagent) and re-run checks.
3. Clean up any temporary worktrees. If a draft PR exists, use the tracker's PR commands (`docs/agents/issue-tracker.md`) to rewrite its body via `pr` (preserving closing references such as `Closes #<id>`), comment the `code-review` reports on it, and mark it ready for review. Otherwise, when the user asks to open a PR, push the branch and create it using `pr` for the body and `docs/agents/issue-tracker.md` for the PR command; if no PR is requested, report completed issues/units, branch name, verification commands and results, and review outcome.
