---
name: writing-for-agents
description: Writing documents for agents. Use when creating or editing skills, or modifying AGENTS.md or CLAUDE.md.
---

# Writing for Agents

Reference for authoring or pruning any document an agent consumes: `SKILL.md`, `AGENTS.md` / `CLAUDE.md`, or supporting reference docs. Grounded in 2026 empirical evaluations of context files and official Agent Skills authoring guidance.

## 1. Structure and Scripts First, Prose Last

Before writing an instruction, ask whether it belongs in prose at all:
- **Mechanically enforceable rules** belong in types, linters, tests, CI gates, or bundled `scripts/` (executed without consuming context tokens)—not in `AGENTS.md` or `SKILL.md`.
- **Assume frontier models are already competent**: omit textbook engineering advice, generic "best practices", and repo directory overviews. Empirical evaluations (ETH Zurich `arXiv:2602.11988`, 2026; REALM `arXiv:2607.27250`, 2026) show unnecessary context files raise cost (>20%) without improving correctness, because models dutifully follow redundant requirements.
- **Environment is a source of truth**: never cache `package.json` scripts, directory trees, or CLI `--help` output in prose where they go stale. Write only what the agent cannot cheaply infer by looking: non-standard conventions, hard invariants, and environment-specific **Gotchas**.

## 2. Budget the Two Loads

Every document or trigger spends one of two budgets:
- **Context load**: always-loaded tokens (`AGENTS.md`, `model-invoked` skill `description`s) paid on every turn whether or not they apply. Keep always-on metadata short, third-person, and narrow—overbroad descriptions cause misfires and truncation when many skills exist.
- **Cognitive load**: what the human must remember to invoke manually (`disable-model-invocation: true`). Default specialized or side-effect workflows to user-invoked; keep `model-invoked` only when autonomous discovery genuinely earns its permanent context cost.

## 3. Calibrate Degrees of Freedom & Progressive Disclosure

- **Match specificity to fragility**: give frontier models **high freedom** (clear goal, invariants, and falsifiable completion criteria) on judgment-heavy tasks—elaborate step-by-step recipes often hinder newer models. Reserve **low freedom** (exact commands or bundled scripts) for fragile, error-prone sequences.
- **Provide defaults, not menus**: state the default path clearly and list narrow escape hatches, rather than presenting equal-weight tool menus.
- **Progressive disclosure**: keep `SKILL.md` lean (well under 500 lines) with only what every run needs. Push conditional rules, schemas, or environment adapters into `references/` behind **explicit load triggers** ("Read `references/herdr-bridge.md` only when dispatching via Herdr"), not vague "see references". Shared docs can be read directly via relative paths (`../other-skill/SKILL.md` or `references/...`); note that `disable-model-invocation: true` removes a skill from automatic `Skill`-tool discovery, not from direct relative-path file reads.

## 4. High-Signal Instruction Craft

- **Gotchas beat essays**: concrete, counter-intuitive traps extracted from real failures ("soft deletes require `deleted_at IS NULL`") deliver far higher ROI than abstract principles.
- **Falsifiable completion criteria**: replace vague stop states ("thoroughly checked") with binary, observable gates ("every public entry point mapped to a test", "command exits 0").
- **Prefer positive framing & concrete templates**: state what to do rather than long "don't" lists (keep prohibitions only for hard guardrails paired with the positive path). When output shape matters, show a compact template rather than describing it in prose.
- **Single source of truth**: define each rule in one file and reference it elsewhere; never copy-paste the same policy block across 3–4 skills.

## 5. Iterate from Traces & Prune Aggressively

- **Read execution traces, not just final outputs**: refine skills based on where real runs actually misfired, looped, or wasted steps.
- **Test every line against deletion**: ask *"would the agent get this wrong without this line?"* If unsure, run a blinded ablation rather than debating.
- **Re-audit on model upgrades**: rules added for older models (forcing pre-edit doc reads, reminding to run tests, rigid recipes) decay into drag on newer models. Prefer **net subtraction** when fixing issues—never layer patch-on-patch prose sediment.
