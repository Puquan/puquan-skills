---
name: puquan-work
description: Execute an issue (#123 / URL), multiple tickets (#133 #144), a docs/plans/ file, or a chat brief end-to-end with Vertical-Slice TDD and mandatory code-review.
disable-model-invocation: true
---

# Puquan Work

Execute concrete engineering work from any structured entry point through local verification and review. Never negotiate away settled requirements; surface real blockers explicitly.

## Step 1: Input Triage & Workspace Safety

1. **Resolve the input**:
   - **Single or multiple Issues (`#133`, `#144`, or tracker issue URLs)**: fetch each issue's full body and comments via `docs/agents/issue-tracker.md` (falling back to the detected tracker CLI such as `tea`, `gh`, `glab`, Linear, or local ticket files; if the required tracker CLI is missing from `PATH`, ask the user whether to help install it). When a ticket links or names an existing plan or spec (such as `docs/plans/*.md` or a parent issue), read that document and treat it as the authoritative input—the ticket summary does not replace it. Also inspect both native blocking dependencies and `Blocked by` edges.
   - **Durable Plan (`docs/plans/*.md`)**: read the plan and extract its `invariants`, `statechart` (if any), `proof bar`, and Vertical-Slice Task Units with dependency edges.
   - **Chat brief / direct prompt**: use the agreed scope from conversation without re-planning.
2. **Branch safety**: check `git status` and current branch. Never write directly on the default branch (`main`/`master`) unless the user explicitly directed that in this session; create or switch to a feature/integration branch. Do not absorb unrelated pre-existing dirty files into your commits.

## Step 2: Pick Execution Mode (Adaptive)

- **Inline Mode** (single issue, small task, or strictly sequential chain): execute directly on the feature branch slice by slice using the **Vertical-Slice TDD Loop** below.
- **Parallel Worktree Mode** (multiple independent issues such as `/puquan-work #133 #144`, or a multi-unit plan with an open parallel frontier):
  1. **Deliver in waves, not mega-branches**: when given a large batch spanning multiple waves or independent PRs (more than ~4 tickets), propose delivering, merging, and closing **one slice or one coherent wave at a time** rather than piling every ticket onto a single branch, unless the user explicitly asks to bundle them.
  2. Create an **integration branch** for the current slice/wave (and optionally push it and open a draft PR via the tracker's PR commands once the first unit merges if the repo closes work via PRs).
  3. Delegate all hands-on work—including debugging and post-review fixes—to fresh-context subagents so the coordinator stays sparse.
  4. Maintain the dependency frontier: for each unblocked unit/ticket in the current wave, spawn a fresh-context **implementer subagent** in its own isolated `git worktree` / branch based on the integration branch. Pass sparse context pointers (issue/plan path, invariants & proof bar, `GLOSSARY.md`/ADRs, prior relevant commits) plus the **Vertical-Slice TDD Loop** below.
  5. As each implementer finishes, merge its branch into the integration branch (resolving conflicts cleanly), track its exact status (**verified complete** vs. **incomplete/blocked**), and unblock downstream frontier tickets until the wave is complete.
  6. Clean up all temporary implementer worktrees at the end.

## Vertical-Slice TDD Loop (Applies to Every Unit)

- **Surface plan or ADR conflicts**: when implementation reveals a constraint that contradicts the agreed plan or an existing accepted ADR, stop and surface the conflict rather than silently drifting.
- **Escalate repeated mistakes**: when the same mistake class appears in at least two independent work units, commits, PRs, or sessions, call the Skill tool with `correct` for read-only, non-blocking diagnosis. Retries within this task do not qualify. Continue the business delivery without changing lint, baselines, CI, or policy; implement accepted hardening only through an explicit `/correct` request or confirmed separate unit, and keep new rules as proposals.
- **Test at public seams**: identify the public interface / seam first (consult `codebase-design` if module boundaries are unclear) and follow `GLOSSARY.md` / ADRs. Every test must pass the two-edit bar in [`../test-audit/SKILL.md`](../test-audit/SKILL.md): fail when observable behavior breaks, survive when internals change.
- **One vertical slice at a time (Red -> Green)**: write one focused failing test with expected values derived from the spec/issue (not recomputed by code under test), confirm it fails for the right reason, then write the minimal implementation to turn it green. When a slice or bug fix guards a general invariant (state transitions, parsing/serialization round-trips, pricing/rounding), prefer a property/invariant test over locking a single fixed example. Avoid **mock drift**: any boundary mock's return values, errors, and side effects must also come from an independent source of truth (recorded response, dependency docs/types, or a contract test) rather than invented behavior. Run the repo's fast inner-loop / targeted test command while iterating on a slice; never batch horizontal tests up front.
- **Satisfy the proof bar (empirical verification)**: for persistence, external side effects, structured outputs/formatting, performance, or behavior that cannot be unit-tested without brittle mocks, verify the real outcome per the plan's **proof bar** (or define one on the spot for issues/briefs): read back persisted files/DB state or real entry-point output, diff against golden fixtures, or compare before/after baseline metrics instead of treating exit 0 or HTTP 200 as done. Skip adding a bad unit test when an empirical check is the honest guard.
- **Zero comment rot**: follow [`../comment-audit/SKILL.md`](../comment-audit/SKILL.md) exemptions; never leave tautologies, workaround excuses, or unverified lint/type suppressions.
- **Scoped commits**: commit only files owned by the completed unit (`git add <owned-files>`), never blind `git add -A` when unrelated changes exist.

## Step 3: Quality Gate, Delivery & Issue Closure

1. Run the repo's full verification gates (configured in `docs/agents/workflow.md`: test suite, typecheck, linter, and build if applicable) on the full branch changes, and confirm every planned **proof bar** and invariant check has empirical evidence.
2. Run `code-review` against the base branch (its Standards axis automatically loads [`../comment-audit/SKILL.md`](../comment-audit/SKILL.md), [`../test-audit/SKILL.md`](../test-audit/SKILL.md), and [`../no-prose/SKILL.md`](../no-prose/SKILL.md) static rules when those surfaces changed). Fix all verified issues (in Parallel Worktree Mode, delegate fixes to a single fresh implementer subagent) and re-run checks.
3. Clean up any temporary worktrees.
4. **Deliver and close resolved issues** (close only after merge to the shared target branch, never on an unmerged local commit):
   - **Follow repo delivery routing**: check `docs/agents/workflow.md` for any repository-defined delivery skill or flow alongside `docs/agents/issue-tracker.md` PR commands.
   - **Explicit `Closes` in PRs**: when updating a draft PR or opening a new PR (writing the body via `pr`), include one explicit `Closes #<id>` line per **verified-complete** issue only—never use range shorthand (such as `#36-#57`), and never list incomplete, skipped, or blocked issues in the PR title or `Closes` lines. Comment `code-review` findings on a draft PR and mark it ready for review.
   - **Post-merge closure reconciliation**: after merging a PR into the target branch (or after verified delivery without a PR), verify that every completed issue actually closed. Because Gitea, GitHub, and GitLab do **not** auto-close issues via `Closes #<id>` when merging into a non-default branch (such as `dev` when `main` is default), comment the merge/PR/commit evidence and close each verified-complete issue via `docs/agents/issue-tracker.md` (if the repo requires explicit authorization for remote issue writes, present the exact verified-complete closure list for one batch confirmation rather than leaving them open silently).
   - **Incomplete or blocked issues**: keep them `open` with a concise status comment stating what remains; never close them with the batch.
   - **No PR/merge requested yet**: report verified-complete vs. remaining issues, branch name, verification commands and results, and review outcome, noting that completed issues stay open pending merge and offering the PR/merge + closure step.
