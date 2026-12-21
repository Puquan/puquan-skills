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
- **Anchor to a durable source**: read the supplied `docs/plans/*.md` path, parent issue (fetch full body + comments via `AGENTS.md` tracker config, legacy `docs/agents/issue-tracker.md` if present, or the detected tracker CLI), or conversation context. If the plan file is still a requirements-only stub from `/shape` (lacking technical design and `U<N>` units), stop and run `/puquan-plan` first. When splitting from conversation alone, persist the shared context first (prefer a parent tracking issue, or a temporary `docs/plans/YYYY-MM-DD-<slug>.md` file) so every ticket cites a reachable artifact—never cite an ephemeral chat session.
- Inspect touched areas of the codebase if not already in context. Match existing codebase domain naming and respect any accepted ADRs covering the area.
- Note any **prefactoring** needed first ("make the change easy, then make the easy change").

### 2. Compress PR Groups & Map All Waves

Review upstream **PR Groups** critically instead of copying them 1:1 (or form vertical-slice tracer bullets when no PR groups exist):

- **Minimize PR count & external stop windows**: merge consecutive same-theme slices with no hard gate between them into one PR, and consolidate preparatory PRs that can share a single external/manual stop window into the same wave. Split only for a real hard gate, repo approval rule, wide-refactor (`expand -> migrate batches -> contract`), or orthogonal bulk cleanup.
- **1 ticket ≈ 1 independently mergeable PR (1 branch / 1 worktree)**: each ticket delivers a complete, green, verifiable slice across layers and fits comfortably in one `/puquan-work` session. Merge tightly coupled units that share the same files or runtime seams into acceptance items inside **one** ticket rather than splitting them across separate agents.
- **Map all waves; publish only the active unblocked wave (3–6 tickets max)**: lay out the full Wave 1..N schedule across the entire plan so the user sees every PR and external stop upfront, while publishing tracker tickets only for the active unblocked wave (plus any orthogonal `Waits on: None` PR group meant for its own worktree/PR). Keep later `hard gate` waves in the parent plan until their gate clears—never create a 10+ ticket backlog that drifts before execution.
- **Keep non-agent work out of `ready-for-agent`**: manual admin, forge branch-protection switches, image pushes, or external approvals stay in the parent plan's manual checklist or an explicit manual ticket without `ready-for-agent`.
- **Declare explicit `Blocked by` edges and external wait types**: distinguish pure merge-order waits from `hard gate` waits (must merge + external action before starting).

### 3. Confirm Global Wave × PR Structure First

Present a **compact global Wave × PR overview** for human review before drafting per-ticket cold-start bodies:

- **Headline**: total waves, total PRs, total external stop windows / manual gates, and which wave publishes now vs. stays in the parent plan.
- **Wave table (all waves, Wave 1..N)**: one row per PR showing **Wave**, **PR / Ticket Title**, **Delivers (1 line)**, **Waits on / Hard Gate**, and **Publish now?** (`Yes — active wave` or `Stay in parent plan`).
- **Compression proposals**: call out any upstream PR groups you merged (or could merge further), or recommend running `/puquan-work` directly without tickets if the scope fits one PR.

Keep this confirmation pass free of cold-start machine fields (file lists, plan anchors, seam contracts); expand those in Step 4 only after the user approves the wave and PR structure.

### 4. Cold-Start Sufficiency Audit & Publish

Before publishing any ticket, audit every draft against the **Cold-Start Sufficiency Test**—an agent in a blank worktree with **zero chat history** must be able to execute it unambiguously from the ticket body, its reachable parent anchor, and the repo alone:
- Cites the **exact reachable anchor** (`#<parent> — PR<k> / U<N>, KTD<M>, R<X>` or committed `docs/plans/<file>.md — PR<k> / U<N>, KTD<M>, R<X>`), never an uncommitted local file path that does not exist in fresh worktrees.
- Carries every relevant **`settled:` decision** and **Forbidden Zone** so the fresh agent does not re-invent rejected alternatives or touch off-limits files.
- Names concrete **Owned Files** and **Patterns to Follow** (existing repo conventions to mirror), avoiding brittle line numbers and pasted source dumps.
- States any **Seam / Lifecycle Contract** (init/dispose order, lock lifetime, multi-entry precedence) whenever touching shared runtime state or upstream ticket outputs.
- Specifies concrete **Verification commands & Empirical Proof Bar** plus any **External / Manual Gates** (`None` or exact stop condition).

Follow the repo's tracker config (`AGENTS.md`, or legacy `docs/agents/issue-tracker.md` if present); otherwise detect the tracker from remotes and configured CLIs (`tea`, `gh`, `glab`, Linear) or ask when ambiguous. If the required tracker CLI is missing from `PATH`, ask whether to install it before falling back to REST API or local files:

- **Real issue tracker (Gitea, GitHub, GitLab, Linear, etc.)**:
  - **Reachable parent source (single source of truth)**: prefer publishing—or updating an existing—**parent tracking issue** with the full approved plan (Goal Capsule, complete Wave 1..N overview, Settled Decisions, Forbidden Zones, KTDs, Seam/Lifecycle Contracts, Proof Bar, and later waves) and anchoring every child ticket to `#<parent>` so temporary `docs/plans/*.md` files need not be committed to Git. Only if `docs/plans/<file>.md` is already committed on the target base branch, anchor child tickets directly to it instead of duplicating the full plan into a parent issue (and sync its PR Groups if Step 3 compressed them).
  - **Publish active-wave child tickets**: publish blockers first so native blocking links and `Blocked by` reference real issue IDs; link each child ticket to `#<parent>` when a parent tracking issue exists; apply `ready-for-agent` only to agent-executable tickets; never close or overwrite an existing parent issue's history.
- **Local files (fallback or when requested)**: write one file per ticket under `.scratch/<slug>/issues/<NN>-<ticket-slug>.md` in dependency order.

Use this self-sufficient ticket template (omit optional lines that genuinely do not apply):

```markdown
## Context & Plan Anchor
- **Source**: `<#parent — PR<k> / U<N> (KTD<M>, R<X>)>` (or committed `<docs/plans/YYYY-MM-DD-<slug>.md — PR<k> / U<N> (KTD<M>, R<X>)>`; never cite a chat session or an uncommitted local file)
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

Close by listing the parent tracking issue (if published) and active-wave ticket IDs/paths, noting that each ready ticket can run independently in its own branch/worktree (e.g., separate Herdr worktree sessions) via `/puquan-work #<id>`, while later waves stay in the parent plan until their gate clears.
