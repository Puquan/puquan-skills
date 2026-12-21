---
name: code-review
description: "Review the changes since a fixed point (commit, branch, tag, or merge-base) along two axes: Standards (does the code follow this repo's documented coding standards?) and Spec (does the code match what the originating issue/spec asked for?). Runs both reviews in parallel sub-agents and reports them side by side. Use when the user wants to review a branch, a PR, work-in-progress changes, or asks to \"review since X\"."
---

Two-axis review of the changes since a fixed point the user supplies:

- **Standards**: does the code conform to this repo's documented coding standards?
- **Spec**: does the code faithfully implement the originating issue / spec?

Both axes run as **parallel sub-agents** so they don't pollute each other's context, then this skill aggregates their findings. Start every sub-agent with a fresh context window.

Detect the issue tracker from `AGENTS.md`, git remotes, or the configured CLI (`gh`, `glab`, `tea`, or legacy `docs/agents/issue-tracker.md` if present) when fetching referenced issues.

## Process

### 1. Pin the fixed point & check scope hygiene

Whatever the user said is the fixed point (a commit SHA, branch name, tag, `main`, `HEAD~5`, etc.). If they didn't specify one, ask for it.

The diff is `git diff --merge-base <fixed-point>` plus the untracked files (`git ls-files --others --exclude-standard`). List the commits with `git log <fixed-point>..HEAD --oneline` and inspect `git diff --stat --merge-base <fixed-point>`.

Before going further, confirm the fixed point resolves (`git rev-parse <fixed-point>`) and the diff is non-empty. A bad ref or empty diff should fail here, not inside two parallel sub-agents.

**Scope Hygiene Circuit-Breaker**: before spawning reviewers, check the diff stat and commit list for branch contamination. If the branch visibly mixes (a) **unrelated bulk mechanical churn** (dozens/hundreds of comment, formatting, or baseline-cleanup files) with core logic changes, or (b) **multiple PR groups / an unclosed external-gate prerequisite** on one branch, emit a top-level **Blocker: Scope Contamination / Unclosed Prerequisite** recommending splitting or closing the prerequisite first instead of running noisy review-fix loops. Continue into full sub-agent review only if the caller explicitly asked to review the combined diff or narrowed the review to one named slice.

### 2. Identify the spec source & active slice

Look for the originating spec, in this order:

1. Issue references in the commit messages (`#123`, `Closes #45`, GitLab `!67`, etc.), fetched via the detected tracker CLI or repo tracker config.
2. A path the user passed as an argument (plus any named **active slice / PR group**, e.g. `PR1` or `U1–U3`).
3. A spec file under `docs/`, `specs/`, or `.scratch/` matching the branch name or feature.
4. If nothing is found, ask the user where the spec is. If they say there isn't one, the **Spec** sub-agent will skip and report "no spec available".

When reviewing one **PR group or unit slice** of a multi-PR plan, scope the **Spec** check strictly to that slice's units, requirements, invariants, and external gates—later PR groups are out of scope (not missing), and implementing them early is scope creep. If the spec carries `settled:` decisions, pass them to the **Spec** sub-agent to catch silent drift, while keeping both reviewers free to report real technical defects or infeasibility at full severity (a `settled:` label never hides a bug).

### 3. Identify the standards sources

Search the repo for every file that documents how code should be written. When `CODING_STANDARDS.md` or `CONTRIBUTING.md` exists, it must be on the list.

On top of whatever the repo documents, the Standards axis always carries the **smell baseline** below: a fixed set of Fowler code smells (_Refactoring_, ch.3) that applies even when a repo documents nothing. Two rules bind it:

- **The repo overrides.** A documented repo standard always wins; where it endorses something the baseline would flag, suppress the smell.
- **Always a judgement call.** Each smell is a labelled heuristic ("possible Feature Envy"), never a hard violation. Like any standard here, skip anything tooling already enforces.

Each smell reads *what it is* → *how to fix*; match it against the diff:

- **Mysterious Name**: a function, variable, or type whose name doesn't reveal what it does or holds. → rename it; if no honest name comes, the design's murky.
- **Duplicated Code**: the same logic shape appears in more than one hunk or file in the change. → extract the shared shape, call it from both.
- **Feature Envy**: a method that reaches into another object's data more than its own. → move the method onto the data it envies.
- **Data Clumps**: the same few fields or params keep travelling together (a type wanting to be born). → bundle them into one type, pass that.
- **Primitive Obsession**: a primitive or string standing in for a domain concept that deserves its own type. → give the concept its own small type.
- **Repeated Switches**: the same `switch`/`if`-cascade on the same type recurs across the change. → replace with polymorphism, or one map both sites share.
- **Shotgun Surgery**: one logical change forces scattered edits across many files in the diff. → gather what changes together into one module.
- **Divergent Change**: one file or module is edited for several unrelated reasons. → split so each module changes for one reason.
- **Speculative Generality**: abstraction, parameters, or hooks added for needs the spec doesn't have. → delete it; inline back until a real need shows.
- **Message Chains**: long `a.b().c().d()` navigation the caller shouldn't depend on. → hide the walk behind one method on the first object.
- **Middle Man**: a class or function that mostly just delegates onward. → cut it, call the real target direct.
- **Refused Bequest**: a subclass or implementer that ignores or overrides most of what it inherits. → drop the inheritance, use composition.
- **Silent Fallback / Zombie Compat**: swallowing errors to return empty or default values, disguising dependency failure as valid empty data, failing open on access/auth checks, or keeping unreferenced dual-path compatibility shims instead of cutting over. → fail loud at the boundary, expose degraded state explicitly, or delete the obsolete path.
- **Seam & Lifecycle Mismatch** *(cross-file check whenever the diff touches shared runtime seams, locks, fixtures, config, or multi-entry paths)*: init/bind and dispose/cleanup called in reverse order (clearing a handle before closing it), a lock released before protected state is written back, conflicting config precedence or missing isolation guards across sibling entry points or external dependencies, or a newly added hook/switch with zero wired callers (dead code). → fix the ordering, lock scope, multi-entry parity, or caller wiring at the seam before merging.

Check the diff for three additional rot surfaces and load their criteria on demand (resolved relative to this `SKILL.md`):

- **Comments & suppressions**: if the diff adds comments or lint/type suppressions (`@ts-ignore`, `eslint-disable`, `# noqa`, `#[allow]`), read [`../comment-audit/SKILL.md`](../comment-audit/SKILL.md) (Exemptions + Phase 1) and include those classification rules (`Tautology`, `Stale`, `Excuse`, ungrounded `Constraint`, guilty `Suppression`) in the Standards sub-agent prompt.
- **Tests**: if the diff adds or modifies tests, read [`../test-audit/SKILL.md`](../test-audit/SKILL.md) (Phase 1) and include its two-edit behavior check (`Tautology`, `Change Detector`, `Excuse`, `Skeleton`) in the Standards sub-agent prompt.
- **Agent prose & architecture docs**: if the diff adds or modifies `AGENTS.md`, `CLAUDE.md`, rules, skills, or architecture/ADR docs, read [`../no-prose/SKILL.md`](../no-prose/SKILL.md) (Steps 1–2 only) and include its static classification rules (claims restating code/checks, mechanically enforceable rules left as prose, duplicate prose beside checks) in the Standards sub-agent prompt. Keep review read-only; never run ablation evals during review.
- **Decision records**: if existing accepted ADRs cover the touched area, report code that contradicts them. Review remains read-only and never demands new ADRs for routine changes.
- **Repeated mistakes**: distinguish a first finding from recurrence across independent work units, commits, PRs, or sessions; retries within one task do not qualify. If a rule already exists, report whether its enforcement is missing, bypassed, or too broad. For a new rule, cite `correct` as a non-blocking proposal path. Review never introduces project policy, a check, or a baseline.

### 4. Spawn both sub-agents in parallel

Issue both sub-agent calls together, in the foreground, and aggregate the reports they return.

**Standards sub-agent prompt** should include:

- Both diff commands and the commit list.
- The list of standards-source files you found in step 3, **plus the smell baseline from step 3** (and any comment-audit / test-audit / no-prose static criteria triggered above) pasted in full, since the sub-agent has no other access to them.
- The brief: "Report, per file/hunk where relevant, (a) every place the diff violates a documented standard: cite the standard (file + the rule); and (b) any baseline smell you spot: name it and quote the hunk. Distinguish hard violations from judgement calls: documented-standard breaches can be hard, but baseline smells are always judgement calls, and a documented repo standard overrides the baseline. Skip anything tooling enforces."

**Spec sub-agent prompt** should include:

- Both diff commands and the commit list.
- The path or fetched contents of the spec, plus the active slice / PR group scope (when reviewing part of a multi-PR plan).
- The brief: "Report: (a) requirements, invariants, proof-bar items, or external gates for the active slice that are missing or only partially closed; (b) unrequested behavior, scope creep (including early work from later PR groups), or silent drift from `settled:` decisions and Forbidden Zones; (c) requirements that look implemented but where the implementation is wrong or infeasible. Quote the spec line for each finding."

If the spec is missing, skip the Spec sub-agent and note this in the final report.

### 5. Aggregate

If Step 1 triggered the **Scope Hygiene Circuit-Breaker**, place that Blocker above the two reports so the caller splits or closes prerequisites before running fix cycles. Present the two reports under `## Standards` and `## Spec` headings, verbatim or lightly cleaned. Do **not** merge or rerank findings, because the two axes are deliberately separate (see _Why two axes_).

End with a one-line summary: total findings per axis, and the worst issue _within each axis_ (if any). Don't pick a single winner across axes: that's the reranking the separation exists to prevent.

## Why two axes

A change can pass one axis and fail the other:

- Code that follows every standard but implements the wrong thing → **Standards pass, Spec fail.**
- Code that does exactly what the issue asked but breaks the project's conventions → **Spec pass, Standards fail.**

Reporting them separately stops one axis from masking the other.
