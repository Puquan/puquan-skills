---
name: grill-with-docs
description: A relentless interview to sharpen a plan or design while recording ADRs and glossary entries as decisions settle.
disable-model-invocation: true
---

Call the Skill tool with `domain-modeling` so you create and update the project's ADRs and `GLOSSARY.md` as decisions settle, while running the design-tree interview below to nail down **WHAT** to build.

## Grounding & Lightweight Exit

- **Look up facts first**: finding facts is your job, never the user's. Before asking or whenever a frontier question needs codebase facts (files, schemas, `GLOSSARY.md`, ADRs), dispatch a read-only subagent with a fresh context window to inspect the repo. Don't block unrelated frontier questions while it runs.
- **Lightweight short-circuit**: if the request is already small, bounded, and low-ambiguity, summarize the settled WHAT (plus any glossary/ADR update) in one short paragraph and hand off to `/puquan-plan` or `/puquan-work`.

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

The session is done when the frontier is empty: every branch visited, nothing silently assumed, and agreed ADRs / glossary terms recorded. Do not edit application code yet. Offer the natural next step: `/puquan-plan`, `/to-tickets`, or `/puquan-work`.
