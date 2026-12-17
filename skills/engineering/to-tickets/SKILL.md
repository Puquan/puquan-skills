---
name: to-tickets
description: Break a docs/plans/ file, parent issue, or conversation into cold-start self-sufficient PR-sized tickets with blocking edges for team or parallel worktree/Herdr execution.
disable-model-invocation: true
---

# To Tickets

Break a durable plan (`docs/plans/*.md`), parent issue, or conversation into **cold-start self-sufficient, PR-sized tickets** with explicit blocking edges so humans or fresh-context `/puquan-work` agents (including parallel worktree or Herdr sessions) can pick up and deliver each ticket without chat history.

## Process

### 1. Gather Context & Grounding

- **Skip ticketing for single-PR coupled work**: if the plan's Delivery Shape is `Single PR` or the units share tightly coupled runtime seams that belong in one continuous PR, do **not** split them into scattered tickets—tell the user to run `/puquan-work <docs/plans/...>` directly.
- **Anchor to a durable source**: read the supplied `docs/plans/*.md` path, parent issue (fetch full body + comments via `docs/agents/issue-tracker.md` or the detected tracker CLI), or conversation context. If the plan file is still a requirements-only stub from `/shape` (lacking technical design and `U<N>` units), stop and run `/puquan-plan` first. When splitting from conversation alone, persist the shared context first (`docs/plans/YYYY-MM-DD-<slug>.md` or a parent tracking issue) so every ticket cites a durable artifact—never cite an ephemeral chat session.
- Inspect touched areas of the codebase if not already in context. Match `GLOSSARY.md` vocabulary and respect ADRs.
- Note any **prefactoring** needed first ("make the change easy, then make the easy change").

### 2. Draft PR-Sized Cold-Start Tickets

Align ticket boundaries directly with the plan's **PR Groups** (or vertical-slice tracer bullets when no PR groups exist):

- **1 ticket ≈ 1 independently mergeable PR (1 branch / 1 worktree)**: each ticket delivers a complete, green, verifiable slice across layers and fits comfortably in one `/puquan-work` session. Merge tightly coupled units that share the same files or runtime seams into acceptance items inside **one** ticket rather than splitting them across separate agents.
- **Ticket only the active unblocked wave (3–6 tickets max)**: on a multi-PR plan, ticket the unblocked PR groups (plus any orthogonal `Waits on: None` PR group meant to run in its own worktree/PR). Leave later `hard gate` PR groups or far-off debt waves in the durable plan until their gate clears—never create a 10+ ticket backlog that drifts before execution.
- **Keep non-agent work out of `ready-for-agent`**: manual admin, forge branch-protection switches, image pushes, or external approvals stay in the plan's manual checklist or an explicit manual ticket without `ready-for-agent`.
- **Declare explicit `Blocked by` edges and external wait types**: distinguish pure merge-order waits from `hard gate` waits (must merge + external action before starting).
- **Wide-refactor exception**: when one mechanical change (renaming a shared symbol/column) fans across hundreds of call sites, sequence it as **expand -> migrate batches -> contract** in dedicated PRs rather than mixing it into feature/architecture tickets.

### 3. Confirm Granularity With the User

Present the proposed breakdown as a numbered list showing **Title**, **PR Group / Plan Anchor**, **Blocked by (and any hard gate)**, **Affected files**, and **What it delivers**. If slices overlap heavily enough to belong in one PR, propose merging them or running `/puquan-work` directly without tickets. Iterate until approved.

### 4. Cold-Start Sufficiency Audit & Publish

Before publishing any ticket, audit every draft against the **Cold-Start Sufficiency Test**—an agent in a blank worktree with **zero chat history** must be able to execute it unambiguously from the ticket body, its anchored plan sections, and the repo alone:
- Cites the **exact plan anchor** (`docs/plans/<file>.md — PR<k> / U<N>, KTD<M>, R<X>`), not just a vague filename.
- Carries every relevant **`settled:` decision** and **Forbidden Zone** so the fresh agent does not re-invent rejected alternatives or touch off-limits files.
- Names concrete **Owned Files** and **Patterns to Follow** (existing repo conventions to mirror), avoiding brittle line numbers and pasted source dumps.
- States any **Seam / Lifecycle Contract** (init/dispose order, lock lifetime, multi-entry precedence) whenever touching shared runtime state or upstream ticket outputs.
- Specifies concrete **Verification commands & Empirical Proof Bar** plus any **External / Manual Gates** (`None` or exact stop condition).

Follow the repo's `docs/agents/issue-tracker.md` when present; otherwise detect the tracker from remotes and configured CLIs (`tea`, `gh`, `glab`, Linear) or ask when ambiguous. If the required tracker CLI is missing from `PATH`, ask whether to install it before falling back to REST API or local files:

- **Real issue tracker (Gitea, GitHub, GitLab, Linear, etc.)**: publish blockers first so native blocking links and `Blocked by` reference real issue IDs; apply `ready-for-agent` only to agent-executable tickets; never close or overwrite the parent issue.
- **Local files (fallback or when requested)**: write one file per ticket under `.scratch/<slug>/issues/<NN>-<ticket-slug>.md` in dependency order.

Use this self-sufficient ticket template (omit optional lines that genuinely do not apply):

```markdown
## Context & Plan Anchor
- **Source**: `<docs/plans/YYYY-MM-DD-<slug>.md — PR<k> / U<N> (KTD<M>, R<X>)>` (or `#parent`; never cite a chat session)
- **Why**: Concrete observed problem or goal motivating this PR slice.

## Settled Decisions & Forbidden Zones
- **Must honor**: `<settled: ...>` choices and hard invariants bearing on this ticket.
- **Forbidden / Out of scope**: Files, contracts, or behaviors this ticket must NOT touch.

## Scope, Files & Patterns
- **Owned files**: `<repo-relative paths to create, modify, or test>`
- **Patterns to follow**: `<existing sibling files / ADRs / conventions to mirror>`
- **Seam / Lifecycle contract**: `<init/dispose ordering, lock scope, multi-entry invariants — omit if isolated>`

## What to Build
End-to-end observable behavior from the caller/user perspective (citing `R-IDs` / `U-IDs` where helpful).

## Acceptance Criteria & Proof Bar
- [ ] Concrete verifiable behavior 1
- [ ] Empirical proof check: `<exact test / lint / readback verification command and expected real side effect>`

## External / Manual Gates
- `None` (or exact out-of-repo action that halts downstream progress until confirmed)

## Blocked by
- `<#issue (merge order | hard gate: ...)>` or `None (ready to start in an isolated branch/worktree)`
```

Close by listing the published ticket IDs/paths and noting that each ready ticket can be run independently in its own branch/worktree (e.g., separate Herdr worktree sessions) via `/puquan-work #<id>`.
