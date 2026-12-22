---
name: puquan-plan
description: Right-sized technical planning (chat brief for small tasks, two-shape architecture sketch for medium work, durable docs/plans/ file with PR groups, seam contracts, and hard gates for large or risky work). Never edits application code.
disable-model-invocation: true
---

# Puquan Plan

Produce a right-sized technical plan answering **HOW** to build and verify the agreed work. Research, design, and write the plan; never implement application code or run mutating build/test commands during this skill.

## Step 1: Ground, Fast-Path Inherit & Size the Task

Read the named files, issue, existing requirements-only plan stub under `docs/plans/` (if `/shape` wrote one), or conversation context—plus any relevant accepted ADRs if present—before choosing a tier.

- **Fast-Path from `/shape`**: when a verified Requirements Contract already exists in chat or in `docs/plans/YYYY-MM-DD-<slug>.md` (marked `<!-- requirements-only ... -->`), **skip WHAT re-interviewing**, preserve every `settled:` decision, Forbidden Zone, and Must-Stop Operation verbatim, remove the requirements-only marker when enriching that **same file** in place, and move directly into sizing and technical design. Only stop and surface a contradiction when live codebase evidence proves a settled decision is infeasible or destructive.
- **No prior `/shape`**: if key product behavior (WHAT) is still ambiguous, ask focused plain-language blocking questions one at a time (or suggest `/shape` if the idea or scope is still open) before locking the plan.

Pick the lightest tier that honestly fits; when uncertain, pick the heavier one:

- **Tier 1 (Chat Brief, Small)**: 1-3 files, one obvious shape, no high-risk surface (no auth, payments, schema migration, or external API contract). Output a 5-10 line brief in chat (files touched, core change, proof check) and offer to run `/puquan-work`. Do **not** create a plan file.
- **Tier 2 (Architect Sketch, Medium)**: crosses modules or has a real interface/data-shape decision, without needing a multi-phase project doc. Trace every touched system, sketch **two genuinely different shapes** (types, signatures, module boundaries), pick the one where each piece of state has one owner and callers need to know least (consult `codebase-design` if module depth/seams are tricky), and confirm with the user. Save to `docs/plans/` only if requested.
- **Tier 3 (Execution Plan, Large / Risky / Explicit Doc Request)**: multi-phase work, touches high-risk surfaces (auth, payments, migrations, concurrency, public APIs), has external/manual gates, will be split into PRs or tickets, or the user asks for a plan document. Continue to Step 2 and write (or enrich in place) `docs/plans/YYYY-MM-DD-<slug>.md` (or the repo's existing plans directory). Treat `docs/plans/*.md` as **ephemeral execution scaffolding**: for multi-PR work prefer publishing to a parent tracking issue via `/to-tickets` instead of committing the plan file; if a plan file is committed, delete it when the work completes, merges locally, or is superseded—never commit completed plans as permanent archives (Git retains history).

At every tier, encode invariants in types, module boundaries, or tests rather than adding prose. When a Tier 2 or Tier 3 design involves multi-step state transitions, async retries, or concurrent user/system actions, sketch a plain-domain Mermaid **statechart** (≤20 transitions, domain/user terms only—no internal variable names—explicitly covering cancel, timeout, retry, and re-entry) aligned with the hard invariants so edge paths are reviewed before coding. Leave unresolved consequential tradeoffs as explicit open questions; if an irreducible, hard-to-reverse architectural tradeoff arises, ask the user whether to record it via `/write-adr` instead of creating an ADR automatically.

## Step 2: Design Boundaries & Compose the Durable Plan (Tier 3)

1. **Trace before designing**: read the real modules, schemas, callers, and CI/config files the work touches so no premise contradicts the live codebase. Address any `Open Technical Probes` from `/shape` by either settling them from code evidence or keeping explicit probe-first acceptance criteria in the relevant unit.
2. **Sketch two shapes (`KTD1`, `KTD2`, ...)**: for any non-trivial boundary or state model, compare two competing designs (types, ownership, data flow) and explain why the chosen shape wins. For any coupled runtime seam, lock, fixture, or multi-entry config, write the exact **Seam / Lifecycle Contract** (init/bind vs. dispose order, lock lifetime vs. state-write ordering, multi-entry precedence, sibling external dependencies) so a cold-start executor never has to guess.
3. **Size Delivery Shape (Single PR default vs. PR Groups)**:
   - Default to **Single PR** (keep coupled sequential units in one PR so one continuous context owns the seams). **Unit granularity still holds**: keep each `U<N>` focused on one cohesive domain or contract seam with its own behavior-oriented test file(s)—never compress disparate domains or dozens of public entry points into one mega-unit and a single monolithic test file.
   - **Minimize PR count & external stop windows**: merge consecutive same-theme slices with no hard gate between them into one PR, and consolidate preparatory work that can share a single external/manual stop window into the same wave. Split into explicit **PR Groups (`PR1`, `PR2`, ...)** only when a real boundary demands it:
     - A later step requires an earlier PR to **merge, deploy, publish an artifact/image, or switch external platform config** before it can start or verify;
     - Repo rules require a separate PR or separate approver; or
     - An **orthogonal bulk mechanical cleanup** (e.g., repo-wide comment/lint/baseline burn-down) would flood review SNR on core architecture or behavior changes.
   - **Hard separation rule**: never place orthogonal repo-wide bulk cleanup in the same PR group or dependency chain as core architecture/behavior changes. Route tangential or bulk debt either to `Deferred to Follow-Up Work` or to its own independent PR group (`Waits on: None — separate branch/PR, never combine with core PRs`).
   - Every PR group declares an explicit **`Waits on:`** line distinguishing:
     - `None` (independent PR — own branch/worktree, parallelizable across separate sessions or Herdr worktrees),
     - `PR<k> (merge order)`, or
     - `PR<k> (hard gate: must merge + <external action> before start)`.
   - Every PR merge must leave the default branch green and safe; no shared artifact may be created by two PRs.
4. **Build what was asked (Anti-Expansion & Exit Triggers)**: add a mechanism the request did not ask for (guard, retry, hook, mode, option, abstraction) only when an existing contract requires it or omitting it risks uncaught or expensive harm (stored data, public API, security, money)—and give it its smallest form wired to real callers in the same unit. Move "while we're here" refactors to `Deferred to Follow-Up Work`. Any temporary scaffolding (probe endpoints, stub resolvers, mock shells, compatibility shims) must declare an explicit `Retired when` exit trigger; when a downstream plan delivers the real capability, plan to cut over and delete the superseded scaffolding in the same delivery unless the user explicitly `settled:` keeping it as a permanent contract.
5. **Pick testing seams & empirical Proof Bar**: choose the fewest, highest public seams that verify observable behavior without coupling to internals (aligned with [`../test-audit/SKILL.md`](../test-audit/SKILL.md)). Match verification style to the problem: integration tests at public seams, contract tests across adapters, property/fuzz or differential tests for parsers, state machines, pricing/rounding, and migrations, golden tests for structured outputs/formatting, and minimal smoke E2E only for critical wiring. Define an empirical **Proof Bar** for real side effects—persisted file/DB readback, API/platform config readback, rendered entry-point state, golden diff, or before/after baseline metrics—rather than settling for HTTP 200 or exit 0.
6. **Write (or enrich in place) `docs/plans/YYYY-MM-DD-<slug>.md`** using stable IDs (`R1..`, `KTD1..`, `U1..`; never renumber) and **one owner per rule** (units cite `R-IDs` / `KTD-IDs` and add unit-local deltas only; drop sections that genuinely do not apply). **Keep tracking IDs (`R<N>`, `KTD<N>`, `U<N>`, `Probe <N>`, phase codes) strictly inside plans, tickets, and PR descriptions**: name all durable files, migrations, symbols, and test files/titles in the plan after domain capabilities and observable behaviors:

```markdown
# <Feature / Initiative Title>

## Goal Capsule
- **Objective**: Observable user/system outcome (still true if implementation changes).
- **Means**: Chosen approach (cite `KTD<N>` when fixed).
- **Delivery Shape**: `Single PR` OR `Multi-PR (PR1..PRk)`.
- **Hard Stop Conditions**: External/manual gates, Must-Stop Operations, or merge-before-start boundaries that halt execution until cleared.

## Goal & Requirements
- Problem frame and concrete requirements (`R1.`, `R2.`, ...).
- **Settled Decisions**: carried forward verbatim from `/shape` or conversation (`settled: user-directed|user-approved — over <alt>: <reason>`).
- **Hard Invariants**: constraints that must hold at every merge.
- **First-Hand Sources**: exact repo files, schemas, or configs.
- **Scope, Forbidden Zones & Deferred**: explicit exclusions, untouched files/contracts, and tangential/bulk debt kept out of core PRs.
- **Must-Stop Operations**: destructive or out-of-repo actions requiring explicit confirmation before execution (omit if none).

## Architecture & Key Technical Decisions
- `KTD1.` Chosen shape (modules, types/signatures, state ownership, schema/API contracts) + alternative considered and why rejected.
- **Seam / Lifecycle Contracts**: explicit ordering and multi-entry invariants across coupled units (omit if single isolated module).
- **Temporary Scaffolding & Exit Triggers**: transitional probes, stubs, or shims with explicit `Retired when` deletion condition, plus any superseded upstream scaffolding this plan retires (omit if none).
- Plain-domain Mermaid statechart (only when multi-step state transitions, retries, or concurrency apply).
- Prototype/type snippet only when it encodes a decision more precisely than prose.
- **Open Technical Probes**: experiment-first items with concrete measurement criteria (omit if none).

## Testing Seams & Proof Bar
- Public seams to test, concrete acceptance criteria, and verification commands.
- Empirical Proof Bar: real side effects to verify (DB/file/API readback, rendered state, golden diff, before/after metrics).

## Implementation Units
<!-- For Multi-PR plans, group units under `### PR1: <Title>` + `Waits on: ...` (omit PR headings for Single PR). -->
### PR1: <Slice Title>
**Waits on**: `None` (or `PR<k> (merge order)` / `PR<k> (hard gate: must merge + <external action> before start)`)

#### U1. <Unit title>
- **Goal**: Observable outcome this unit delivers.
- **Requirements / Invariants**: `R1, KTD1` (cite owning IDs; unit-local deltas only).
- **Dependencies**: `None` (or `U1, U2`).
- **Files**: Repo-relative paths to create, modify, or test.
- **Patterns to Follow**: Existing sibling files or conventions to mirror (omit if greenfield).
- **Seam / Lifecycle Contract**: Ordering, locking, or multi-entry invariants this unit must uphold (omit if none).
- **External / Manual Gates**: `None` (or exact out-of-repo action—platform switch, image push, live runner probe—that blocks completion and downstream unlock).
- **Proof Check**: Concrete test command + empirical side-effect verification for this unit.
```

7. **Pre-Write Fidelity Check**: before reporting the plan ready, verify (a) every `settled:` decision, Forbidden Zone, and Must-Stop Operation from `/shape`/chat is preserved verbatim, (b) every out-of-repo merge/config/deploy/probe step is isolated behind a `hard gate` PR boundary rather than buried mid-unit, (c) zero orthogonal bulk cleanup is mixed into a core PR group, (d) coupled units state their Seam / Lifecycle Contract explicitly so a fresh-context executor does not have to guess, (e) PR groups are compressed to the fewest PRs and external stop windows (no consecutive same-theme slices split without a hard gate) without packing disparate domains into one mega-unit, and (f) durable file/test paths use domain names (zero plan/phase/probe IDs) and every temporary scaffold declares its `Retired when` trigger (retiring superseded upstream scaffolding rather than keeping it alive by default).

## Step 3: Handoff (Stop and Wait)

- **Tier 1 / Tier 2**: present the brief/sketch and ask whether to proceed with `/puquan-work` (or save as a durable plan).
- **Tier 3**: report the saved path (`docs/plans/YYYY-MM-DD-<slug>.md`), show a compact **Wave × PR overview** for Multi-PR plans (total waves, total PRs, external stop windows, and one line per PR with its gate—or a 1-2 line summary for Single PR), and present three next-step options, then stop:
  1. **`/interrogate`**: red-team this plan against the live codebase before writing code (recommended for large or risky designs).
  2. **`/to-tickets`**: split ready, independently mergeable PR groups into cold-start self-sufficient issues for team delegation or parallel worktree/Herdr execution.
  3. **`/puquan-work`**: implement directly from this plan file (one PR group per branch, or ask execution mode at kickoff).
