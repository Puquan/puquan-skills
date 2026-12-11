---
name: to-tickets
description: Break a docs/plans/ file, parent issue, or conversation into vertical-slice tracer-bullet tickets with blocking edges and publish them to the configured issue tracker (or local files).
disable-model-invocation: true
---

# To Tickets

Break a plan (`docs/plans/*.md`), parent issue, or conversation into **vertical-slice tracer-bullet tickets**, each declaring its **blocking edges**, so humans or `/puquan-work` agents can pick them up independently.

## Process

### 1. Gather Context & Grounding

- **Skip ticketing for single-PR work**: if the user intends to execute the whole scope continuously in one PR, suggest running `/puquan-work <docs/plans/...>` directly rather than creating remote tickets.
- **Anchor to a durable source**: read the supplied `docs/plans/*.md` path, parent issue (fetch full body + comments via `docs/agents/issue-tracker.md` or the detected tracker CLI), or conversation context. When splitting multiple tickets from conversation context alone (e.g., an audit or chat plan), persist the shared context and evidence first (`docs/plans/YYYY-MM-DD-<slug>.md` or a single parent tracking issue) so every ticket cites a durable artifact—never cite an ephemeral chat session (such as `"this conversation"` or `"today's audit"`).
- Explore touched areas of the codebase if not already in context. Match `GLOSSARY.md` vocabulary and respect ADRs.
- Note any **prefactoring** needed first ("make the change easy, then make the easy change").

### 2. Draft Vertical Slices

Break the work into **PR-sized tracer-bullet** tickets:

- **1 ticket ≈ 1 independently mergeable PR**: each slice cuts a narrow but **complete** path across layers (schema, logic, API/UI, tests), is independently verifiable or demoable, and fits inside a single fresh context window. Merge tightly coupled sub-items that modify the same files or must ship together into acceptance checklist items inside one ticket instead of splitting them into micro-tickets.
- **Keep batches lean**: aim for **3–6 tickets** for the active wave. If the draft exceeds **8 tickets**, consolidate adjacent slices or ticket only the active wave while leaving later waves (such as multi-module debt burn-down) in the durable plan.
- **Keep non-agent work out of `ready-for-agent`**: manual admin or external-permission tasks (e.g., forge branch-protection settings) stay in the plan's manual checklist or an explicit manual ticket without `ready-for-agent`.
- Declare explicit **Blocked by** edges; tickets with no blockers can start in parallel.
- **Wide-refactor exception**: when one mechanical change (renaming a shared symbol/column) fans across hundreds of call sites, sequence it as **expand -> migrate batches -> contract** rather than forcing a single vertical slice.

### 3. Confirm Granularity With the User

Present the proposed breakdown as a numbered list showing **Title**, **Blocked by**, **Affected areas**, and **What it delivers**. If the draft exceeds 8 tickets—or if the slices overlap heavily enough to belong in one PR—explicitly propose merging slices or running `/puquan-work` directly without tickets. Iterate until approved.

### 4. Publish Tickets

Follow the repo's `docs/agents/issue-tracker.md` when present; otherwise detect the tracker from remotes and configured CLIs (`tea`, `gh`, `glab`, Linear) or ask the user when the host or primary remote is ambiguous. If the required tracker CLI is missing from `PATH`, ask the user whether to help install it before falling back to REST API or local files:

- **Real issue tracker (Gitea, GitHub, GitLab, Linear, etc.)**: publish one issue per ticket in dependency order (blockers first) so both native blocking dependencies (when supported) and the body's `Blocked by` section reference real issue IDs. Link the durable `docs/plans/*.md` path or parent issue in each ticket body, and apply the `ready-for-agent` label only to agent-executable tickets when it exists or can be created unless told otherwise. Never close or overwrite the parent issue.
- **Local files (fallback or when requested)**: write one file per ticket under `.scratch/<slug>/issues/<NN>-<ticket-slug>.md` in dependency order.

Every ticket must pass the **fresh-context test**: an agent with zero chat history can execute it unambiguously from the ticket body, its linked durable plan/parent issue, and the repository alone. Keep durable references (affected modules/file paths, symbol or command names, ADR IDs, concrete observed evidence/repro, and out-of-scope boundaries); avoid fragile line numbers and pasted source dumps (include type/state snippets only when they lock a contract):

```markdown
## Context
Source: <docs/plans/... or #parent; omit if fully self-contained — never cite a chat session>
<Concrete observed problem, evidence, or decision motivating this slice>

## Scope & references
- Affected areas: <modules/file paths, ADR IDs, or repro commands>
- Out of scope: <explicit boundary, if any>

## What to build
End-to-end observable behavior from the caller/user perspective.

## Acceptance criteria
- [ ] Concrete verifiable behavior 1
- [ ] Concrete verifiable behavior 2

## Blocked by
- <#issue or None (ready to start)>
```

Close by listing the published ticket IDs/paths and noting that each slice or wave can be executed, merged, and closed via `/puquan-work #id` (or `/puquan-work #id1 #id2` for a small parallel batch).
