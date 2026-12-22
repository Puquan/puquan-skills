---
name: puquan-work
description: Execute an issue (#123 / URL), multiple tickets (#133 #144), a docs/plans/ file, or a chat brief end-to-end—locking execution and delivery mode once at kickoff, then running autonomously with Hard Stop Gates, Vertical-Slice TDD, and code-review.
disable-model-invocation: true
---

# Puquan Work

Execute concrete engineering work from any structured entry point through local verification, review, and agreed delivery. Honor settled decisions and plan authority; stop on real blockers instead of silently drifting.

## Step 1: Input Triage, Sufficiency Check & Kickoff Mode Lock

1. **Resolve the input & verify cold-start sufficiency**:
   - **Single or multiple Issues (`#133`, `#144`, or tracker URLs)**: fetch each issue's full body and comments via the repo's tracker config (`AGENTS.md`, or legacy `docs/agents/issue-tracker.md` if present) and detected tracker CLI (`tea`, `gh`, `glab`, Linear, or local ticket files; if the required CLI is missing from `PATH`, ask whether to install it). When a ticket links a `docs/plans/*.md` anchor or parent issue, read those anchored sections and treat them as authoritative. Inspect both native blocking edges and `Blocked by` lines.
   - **Durable Plan (`docs/plans/*.md`)**: read `Goal Capsule`, `Settled Decisions`, `Hard Invariants`, `Forbidden Zones`, `Must-Stop Operations`, `Delivery Shape` (PR groups + `Waits on`), `Testing Seams & Proof Bar`, and the active group's `U<N>` units.
   - **Chat brief / direct prompt**: use the agreed scope from conversation without re-planning.
   - **Fail-fast sufficiency guard**: if the plan is still a requirements-only stub from `/shape` (`<!-- requirements-only ... -->`, lacking technical design and `U<N>` units), stop and tell the user to run `/puquan-plan` first. If a cold-start ticket lacks critical contract details (ambiguous acceptance/proof bar, missing upstream seam, or contradicts live code), stop and report the exact gap instead of guessing.
2. **Branch safety**: check `git status` and current branch. Never write directly on the default branch (`main`/`master`) unless explicitly directed in this session; create or switch to a feature branch and never absorb unrelated pre-existing dirty files into commits.
3. **Lock execution & delivery mode ONCE at kickoff (then run autonomously)**:
   - Skip asking only when the user already specified both mode and delivery target in the invoking prompt, or when the task is a trivial 1–2 file edit.
   - Otherwise ask **once** using the harness's blocking question tool (`ask_question` / `AskUserQuestion`, or concise numbered options in chat) to lock:
     - **Execution mode**:
       1. **Inline continuous (Recommended for 1 PR / coupled units / single-worktree sessions)**: execute every unit, cross-seam check, and review fix in one continuous context.
       2. **Parallel worktree subagents (same PR group, orthogonal leaf units only)**: isolate orthogonal units passing the Parallel Safety Check in native worktrees; coordinator inspects real diffs and owns commits.
       3. **Multi-PR / Herdr worktree owners** *(offer when `$HC_TERMINAL_ID` / `hc` is available or given multiple independent PR groups/tickets)*: spawn 1 isolated worktree + 1 owner per independent unblocked PR/ticket (each running inline on its own branch/PR—never combined onto one mega-branch).
     - **Scope & delivery target** (confirm the single active PR group when running single-branch mode on a multi-PR plan):
       1. **Local verified + `code-review`** (clean branch ready for review, no push/PR).
       2. **Autonomous PR delivery** (verify + `code-review` + push + open/update PR, stopping only on a Hard Stop Gate or Must-Stop Operation).
   - Once confirmed, execute **fully autonomously** until the target is met or a Hard Stop Gate triggers—no mid-flight check-ins.

## Step 2: Hard Stop Gates & Execution Modes

### Hard Stop Gate (Circuit-Breaker — Governs Every Mode and Frontier)

1. **Strict completion bar**: a unit is `verified complete` ONLY when all of its code changes, local tests, empirical Proof Bar checks, AND any `External / Manual Gates` (PR merge, platform/branch-protection switch, image/package publish, live runner probe) are observably satisfied or explicitly confirmed by the user. Never relax completion criteria to claim green.
2. **Stop immediately on partial completion, unmet external gate, or Must-Stop Operation**: do **not** unlock downstream units or dependent PR groups. Commit only if the completed slice stands cleanly and green on its own; report exact completed vs. blocked items and the exact human/external action required, then hand off.
3. **One PR group per branch (single-branch modes)**: never pull an independent PR group or orthogonal bulk cleanup (e.g., repo-wide comment/baseline burn-down) onto the active branch.
4. **Plan & settled-decision fidelity (`Build what was asked`)**: never silently alter `settled:` decisions, touch Forbidden Zones, widen scope into Non-Goals/Deferred, or invent unrequested hooks/options/abstractions (every new hook or seam must be wired to real callers in the same unit). If live code invalidates a settled decision or hard invariant, stop and surface the conflict.
5. **2-Strike Root-Cause Rule**: if two fix attempts for the same failing check fail, stop patching symptoms—state and test the shared assumption (invoke `diagnosing-bugs` if non-trivial) before editing again.

### Execution Modes

- **Inline Mode (Default for 1 PR / coupled work)**: execute every unit in the active PR group sequentially in this context via the **Vertical-Slice TDD & Cross-Seam Loop** below. Keep coupled seams, debugging, and review fixes in this continuous context so assumptions across units never fracture. Give a sequential unit a fresh subagent only if this context is genuinely crowded AND the unit has a clean, self-contained interface boundary.
- **Parallel Worktree Subagents Mode (Strict opt-in within one PR group)**: dispatch fresh-context implementer subagents in isolated `git worktree`/branches (capped at 3–4 concurrent workers) **only** for unblocked units in the **same active PR group** that pass the **Parallel Safety Check**:
  1. Every prerequisite is already `verified complete` and committed on the integration branch.
  2. Disjoint files **and** disjoint semantic/runtime surfaces (no shared types/APIs, lifecycle/lock/DB/env singletons, shared fixtures, migrations, or lockfiles).
  3. Expected merge + verification cost is clearly lower than serial authoring, and unit size justifies cold-start ramp-up.
  - Pass each worker a **bounded unit packet** (Goal Capsule, relevant Invariants / `settled:` decisions / Forbidden Zones, its `U<N>` spec, relevant Proof Bar, and any relevant accepted ADRs)—never "read the whole plan".
  - **Orchestrator owns integration**: inspect every worker's real `git diff` (never trust handoff summaries alone), run authoritative verification, make canonical scoped commits, and clean up worktrees. Abort parallel waves and finish serially if unplanned edits or semantic collisions occur.
- **Multi-PR / Herdr Worktree Owners Mode (Across independent PRs/tickets)**: launch only truly unblocked independent PR groups/tickets (`Waits on: None`; never launch downstream `hard gate` PRs early). Give each owner its own isolated Git worktree + branch (`git worktree add`), full cold-start ticket/PR packet, and locked delivery rules (execute its own PR inline without nested subagents; report once on completion or blocker only). When running in Herdr (`$HC_TERMINAL_ID` set), consult `hc --skill` for exact CLI syntax, launch persistent interactive owners via `hc run --bg --cwd <worktree>`, and wait by event (`hc wait --children`, never `sleep` polling). Inspect every owner's actual `git diff` and verification output independently before accepting delivery, and clean up only temporary worktrees/terminals you spawned.

## Vertical-Slice TDD & Cross-Seam Loop (Applies to Every Unit)

- **Escalate repeated mistakes**: when the same mistake class appears in at least two independent work units, commits, PRs, or sessions, call `correct` for read-only, non-blocking diagnosis (retries within one task do not qualify). Continue delivery without changing lint, baselines, CI, or policy unless explicitly authorized.
- **Test at public seams & keep assertions honest**: identify the public interface / seam first (consult `codebase-design` if module boundaries are unclear) and respect any accepted ADRs covering the area. Every test must pass the two-edit bar in [`../test-audit/SKILL.md`](../test-audit/SKILL.md): fail when observable behavior breaks, survive when internals change. Keep test cases focused and isolated—assert concrete observable outcomes, persisted state, and negative/rejection paths rather than broad non-error checks (e.g., `status !== 500` or loose multi-status sets), monolithic multi-scenario test blocks, bypassed real boundaries, or destructive teardown that disables invariants/triggers or leaks shared state across tests. Name durable files, migrations, and test titles after domain capabilities and observable behaviors (never leak plan, phase, probe, or review IDs into code or test names).
- **One vertical slice at a time (Red -> Green)**: write one focused failing test with expected values derived from the spec/issue (not recomputed by code under test), confirm it fails for the right reason, then write the minimal implementation to turn it green. Prefer property/invariant tests for state transitions, parsing/serialization round-trips, or pricing/rounding. Avoid **mock drift**: boundary mocks must derive from an independent source of truth (recorded response, dependency types/docs, or contract test). Run the fast targeted loop while iterating; never batch horizontal tests up front.
- **Retire superseded scaffolding**: when a unit delivers the real capability that satisfies an existing temporary probe, stub, or compatibility shim's exit trigger, cut callers over and delete the obsolete scaffolding in the same unit/branch unless a `settled:` decision preserves it.
- **Satisfy the empirical Proof Bar**: for persistence, external side effects, structured outputs, performance, or behavior that cannot be unit-tested without brittle mocks, verify the real outcome per the plan's Proof Bar (persisted file/DB/API readback, rendered entry-point state, golden diff, before/after metrics) instead of treating exit 0 or HTTP 200 as done.
- **Cross-Seam & Lifecycle Check** *(mandatory before committing any unit touching shared seams, locks, fixtures, config, or multi-entry paths)*: trace and verify (a) init/bind vs. dispose/cleanup order (never clear a reference before releasing/closing it), (b) lock lifetime covers every protected state write, (c) config precedence and isolation guards match across all entry points and cover sibling external dependencies, and (d) every new hook/flag is wired at its real callers (zero dead switches).
- **Zero comment rot**: follow [`../comment-audit/SKILL.md`](../comment-audit/SKILL.md) exemptions; never leave tautologies, workaround excuses, or unverified lint/type suppressions.
- **Scoped commits**: stage and commit only files owned by the completed unit (`git add <owned-files>`), never blind `git add -A`.

## Step 3: Quality Gate, Delivery & Issue Closure

1. Run the repo's full verification gates (from the authoritative task runner / `AGENTS.md`: test suite, typecheck, linter, build) on the branch changes and confirm every planned Proof Bar and invariant has empirical evidence.
   - **Fault-injection spot-check (high-risk changes)**: when the branch changes security/auth/permission boundaries, tenant or data isolation, persistence invariants, concurrency/locking, or critical state transitions, run a 3–5 point live fault-injection check before `code-review` (temporarily break a real guard, boundary condition, or side effect, run the scoped test to verify it turns red, then revert and confirm a clean diff; see [`../test-audit/SKILL.md`](../test-audit/SKILL.md)). Fix any test that stays green on a broken guard before requesting review.
2. Run `code-review` against the base branch, passing the active plan path and active PR group / unit slice when executing part of a multi-PR plan.
   - If `code-review` triggers a **Scope Contamination / Unclosed Prerequisite** circuit-breaker, stop and split or close the prerequisite first instead of looping review-fix rounds.
   - Fix all verified findings **inline in this context** when files or seams are already loaded or coupled (delegate to file-grouped subagents only for many disjoint unread files), then re-run checks.
3. Clean up any temporary worktrees or spawned terminals.
4. **Deliver and close resolved issues** per the locked delivery target (close issues only after merge to the shared target branch, never on an unmerged local commit):
   - **Retire finished plan scaffolding & reconcile shared docs**: when work completes—whether via final PR, local verified merge, or a superseding plan—delete the retired `docs/plans/*.md` file in the same delivery (never commit completed plans as permanent archives; Git retains history) unless the user explicitly asked to keep it. Reconcile any authoritative repo docs (architecture, contracts, roadmap) whose shared facts changed across merged slices so no cross-document contradictions remain.
   - **Follow repo delivery routing**: check `AGENTS.md` and the detected tracker CLI (`gh`, `glab`, `tea`, or legacy `docs/agents/issue-tracker.md` if present) for PR commands.
   - **Explicit `Closes` in PRs**: write the PR body via `pr` with one explicit `Closes #<id>` line per **verified-complete** issue only—never range shorthand, and never list incomplete, skipped, or blocked issues. Comment `code-review` findings on a draft PR and mark it ready.
   - **Post-merge closure reconciliation**: after merging into the target branch, verify every completed issue actually closed (Gitea/GitHub/GitLab do not auto-close on non-default target branches like `dev`); comment merge/PR/commit evidence and close each verified-complete issue via the repo's tracker CLI (asking once for batch authorization if required).
   - **Incomplete or blocked issues**: keep them `open` with a concise status comment naming what remains; never close them with the batch.
   - **Local-only delivery or remaining PR groups**: report verified-complete vs. remaining PR groups/issues (naming exact external gates or next `/puquan-work` command), branch name, verification commands/results, and review outcome.
