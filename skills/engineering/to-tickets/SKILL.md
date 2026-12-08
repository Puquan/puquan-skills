---
name: to-tickets
description: Break a docs/plans/ file, parent issue, or conversation into vertical-slice tracer-bullet tickets with blocking edges and publish them to the configured issue tracker (or local files).
disable-model-invocation: true
---

# To Tickets

Break a plan (`docs/plans/*.md`), parent issue, or conversation into **vertical-slice tracer-bullet tickets**, each declaring its **blocking edges**, so humans or `/puquan-work` agents can pick them up independently.

## Process

### 1. Gather Context & Grounding

- Read the supplied source: a `docs/plans/*.md` path, an issue URL/number (fetch full body + comments via `docs/agents/issue-tracker.md` or the detected tracker CLI), or the current conversation context.
- Explore touched areas of the codebase if not already in context. Match `GLOSSARY.md` vocabulary and respect ADRs.
- Note any **prefactoring** needed first ("make the change easy, then make the easy change").

### 2. Draft Vertical Slices

Break the work into **tracer-bullet** tickets:

- Each slice cuts a narrow but **complete** path across layers (schema, logic, API/UI, tests), never a horizontal single-layer batch.
- Each completed slice is independently verifiable or demoable and fits inside a single fresh context window.
- Declare explicit **Blocked by** edges; tickets with no blockers can start in parallel.
- **Wide-refactor exception**: when one mechanical change (renaming a shared symbol/column) fans across hundreds of call sites, sequence it as **expand -> migrate batches -> contract** rather than forcing a single vertical slice.

### 3. Confirm Granularity With the User

Present the proposed breakdown as a numbered list showing **Title**, **Blocked by**, and **What it delivers**. Ask whether granularity and blocking edges look right, and iterate until approved.

### 4. Publish Tickets

Follow the repo's `docs/agents/issue-tracker.md` when present; otherwise detect the tracker from remotes and configured CLIs (`tea`, `gh`, `glab`, Linear) or ask the user when the host or primary remote is ambiguous. If the required tracker CLI is missing from `PATH`, ask the user whether to help install it before falling back to REST API or local files:

- **Real issue tracker (Gitea, GitHub, GitLab, Linear, etc.)**: publish one issue per ticket in dependency order (blockers first) so both native blocking dependencies (when supported) and the body's `Blocked by` section reference real issue IDs. Link the source `docs/plans/*.md` path or parent issue in each ticket body, and apply the `ready-for-agent` label when it exists or can be created unless told otherwise. Never close or overwrite the parent issue.
- **Local files (fallback or when requested)**: write one file per ticket under `.scratch/<slug>/issues/<NN>-<ticket-slug>.md` in dependency order.

Use this concise ticket body shape (avoid fragile line-level code dumps; include type/state snippets only when they lock a contract):

```markdown
## Context
Source plan or parent issue: <docs/plans/... or #parent>

## What to build
End-to-end observable behavior from the caller/user perspective.

## Acceptance criteria
- [ ] Concrete verifiable behavior 1
- [ ] Concrete verifiable behavior 2

## Blocked by
- <#issue or None (ready to start)>
```

Close by listing the published ticket IDs/paths and noting that any subset can now be executed via `/puquan-work #id1 #id2`.
