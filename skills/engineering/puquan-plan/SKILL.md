---
name: puquan-plan
description: Right-sized technical planning (chat brief for small tasks, two-shape architecture sketch for medium work, durable docs/plans/ file for large or risky work). Never edits application code.
disable-model-invocation: true
---

# Puquan Plan

Produce a right-sized technical plan answering **HOW** to build and verify the agreed work. Research, design, and write the plan; never implement application code or run mutating build/test commands during this skill.

## Step 1: Ground & Size the Task

Read the named files, issue, or conversation context (plus `GLOSSARY.md` and relevant ADRs if present) before choosing a tier. Pick the lightest tier that honestly fits; when uncertain, pick the heavier one:

- **Tier 1 (Chat Brief, Small)**: 1-3 files, one obvious shape, no high-risk surface (no auth, payments, schema migration, or external API contract). Output a 5-10 line brief in chat (files touched, core change, proof check) and offer to run `/puquan-work`. Do **not** create a plan file.
- **Tier 2 (Architect Sketch, Medium)**: crosses modules or has a real interface/data-shape decision, without needing a multi-phase project doc. Trace every touched system, sketch **two genuinely different shapes** (types, signatures, module boundaries), pick the one where each piece of state has one owner and callers need to know least (consult `codebase-design` if module depth/seams are tricky), and confirm with the user. Save to `docs/plans/` only if requested.
- **Tier 3 (Durable Plan, Large / Risky / Explicit Doc Request)**: multi-phase work, touches high-risk surfaces (auth, payments, migrations, concurrency, public APIs), will be split into issues, or the user asks for a plan document. Continue to Step 2 and write a file under `docs/plans/YYYY-MM-DD-<slug>.md` (or the repo's existing plans directory if one already exists).

At every tier, encode invariants in types, module boundaries, or tests rather than adding prose. When a Tier 2 or Tier 3 design involves multi-step state transitions, async retries, or concurrent user/system actions, sketch a plain-domain Mermaid **statechart** (≤20 transitions, domain/user terms only—no internal variable names—explicitly covering cancel, timeout, retry, and re-entry) aligned with the hard invariants so edge paths are reviewed before coding. Leave unresolved consequential tradeoffs as explicit open questions; if the user wants a permanent ADR for an irreducible tradeoff, suggest `/domain-modeling`.

If key product behavior (WHAT) is still ambiguous, ask focused blocking questions one round at a time (or suggest `/grill-me` if the scope is wide open) before locking the plan.

## Step 2: Compose the Durable Plan (Tier 3)

1. **Trace before designing**: read the real modules, schemas, and callers the work touches so no premise contradicts the live codebase.
2. **Sketch two shapes**: for any non-trivial boundary or state model, compare two competing designs (types, ownership, data flow) and explain why the chosen shape wins.
3. **Pick testing seams & proof bar**: choose the fewest, highest public seams that verify observable behavior without coupling to internals (aligned with [`../test-audit/SKILL.md`](../test-audit/SKILL.md)). Match verification style to the problem: integration tests at public seams, contract tests across adapters, property/fuzz or differential tests for parsers, state machines, pricing/rounding, and migrations, golden tests for structured outputs/formatting, and minimal smoke E2E only for critical wiring. Define an empirical **proof bar** for real side effects—persisted file/DB readback, rendered entry-point state, golden diff, or before/after baseline metrics—rather than settling for HTTP 200 or exit 0.
4. **Write `docs/plans/YYYY-MM-DD-<slug>.md`** with these sections (drop any section that genuinely does not apply):

```markdown
# <Feature / Initiative Title>

## Goal & Invariants
- Problem and desired user/system outcome.
- Hard invariants that must hold.
- Explicitly Out of Scope (Non-Goals).

## Architecture & Key Decisions
- Chosen shape (modules, types/signatures, state ownership, schema/API contracts).
- Alternative considered and why it was rejected.
- Plain-domain Mermaid statechart (only when multi-step state transitions, retries, or concurrency apply).
- Prototype/type snippet only when it encodes a decision more precisely than prose.

## Testing Seams & Proof Bar
- Public seams to test, concrete acceptance criteria, and verification commands.
- Proof bar: observable real-world side effects to verify (file/DB readback, real entry-point/rendered output, golden diff, or before/after baseline metrics).

## Vertical-Slice Task Units
Numbered, end-to-end verifiable slices sized for a single fresh context window:
1. **<Unit title>** (Blocked by: None) — observable outcome, owned areas, proof check.
2. **<Unit title>** (Blocked by: #1) — ...
```

## Step 3: Handoff (Stop and Wait)

- **Tier 1 / Tier 2**: present the brief/sketch and ask whether to proceed with `/puquan-work` (or save as a durable plan).
- **Tier 3**: report the saved path (`docs/plans/YYYY-MM-DD-<slug>.md`) and present three next-step options, then stop:
  1. **`/interrogate`**: red-team this plan against the live codebase before writing code (recommended for large or risky designs).
  2. **`/to-tickets`**: split this plan into vertical-slice issues (configured issue tracker or local files) for team delegation or parallel automation.
  3. **`/puquan-work`**: implement directly from this plan file.
