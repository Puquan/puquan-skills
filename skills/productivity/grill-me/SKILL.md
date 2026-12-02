---
name: grill-me
description: A relentless interview to sharpen a vague plan or design before planning or coding.
disable-model-invocation: true
---

Interview the user relentlessly until you reach a shared understanding of **WHAT** to build. Map the problem as a **design tree**: every decision branches into the decisions that hang off it.

## Grounding & Lightweight Exit

- **Look up facts first**: finding facts is your job, never the user's. Before asking or whenever a frontier question needs codebase facts (files, schemas, `GLOSSARY.md`, ADRs), dispatch a read-only subagent with a fresh context window to inspect the repo. Don't block unrelated frontier questions while it runs.
- **Lightweight short-circuit**: if the request is already small, bounded, and low-ambiguity after a quick grounding read, do not manufacture interview rounds. Summarize the settled WHAT in one short paragraph and hand off directly to `/puquan-plan` or `/puquan-work`.

## Design-Tree Rounds

Work the tree in **rounds**. The **frontier** is every open decision whose prerequisites are already settled. Ask the whole frontier in one round, numbered, with your recommended answer. Word each question so `"yes"` accepts your recommendation. Wait for the user's answers before recomputing the next frontier.

Format each round like this:

```
❓ **Q1** - **<question title>**: <question body, including concrete options when helpful>

➡️ <your recommended answer>

---

❓ **Q2** - **<question title>**: <question body>

➡️ <your recommended answer>
```

A question whose answer depends on another question still open in this round belongs to a later round, never this one.

## Completion & Handoff

The session is done when the frontier is empty: every branch visited, nothing silently assumed. Restate the settled WHAT briefly and do not edit code yet. Offer the natural next step:
- `/puquan-plan` to shape HOW (or write a durable plan under `docs/plans/`),
- `/to-tickets` to split directly into vertical-slice issues, or
- `/puquan-work` to implement immediately if the change is small.
