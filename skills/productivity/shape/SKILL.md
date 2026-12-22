---
name: shape
description: Explore a rough idea or clarify an ambiguous requirement into a grounded, plain-language Requirements Contract ready for /puquan-plan or /puquan-work.
disable-model-invocation: true
---

# Shape

Turn a rough idea, pain point, or draft requirement into a grounded, unambiguous **WHAT** contract before planning or coding. Never write application code, modify repository code, or execute destructive/external operations during this skill. Match the user's conversation language naturally, using plain, concrete words without padding or gratuitous jargon.

## Step 0: First-Hand Grounding & Alignment

1. **Read first-hand materials first**: inspect the actual referenced files, schemas, configs, logs, and relevant accepted ADRs if present before asking anything (dispatch a read-only fresh-context subagent when broad repo scouting is needed). Never rely on secondhand guesses.
2. **Restate in plain words**: open with 2–4 plain sentences stating **the goal**, **the real problem**, and **the current starting point or blocker**—strictly from what the user said and what you verified, without smuggling in unasked features.
3. **Confirm alignment**: ask the user to confirm (`A: Accurate, continue (Recommended)` / `B: Adjust — tell me what's off`) before moving on.
4. **Lightweight short-circuit**: if the request is already small, bounded, and low-ambiguity after grounding, skip Beats 1–2, emit a concise chat Requirements Contract, and offer the Step 3 handoff directly.

## Beat 1: Explore & Diverge (Only When Direction Is Open or Ambiguous)

Skip straight to Beat 2 when the user already has a clear direction or requirement draft.

- **Disambiguate first**: if the description could point to 2–3 distinct technical or product problems, list them in plain language (adding a brief parenthetical explanation only for unavoidable domain terms), name the concrete observable signal that separates them, and recommend the most likely fit.
- **Surface blind spots & compare directions**: point out 2–4 high-impact constraints or failure modes the user has not mentioned yet, then lay out **2–3 genuinely distinct directions**. For each direction, ground it in a concrete project scenario (what happens to a real actor/object, what gets easier, and what new cost or failure mode appears) and take a clear stance.
- **Gate**: do not enter Beat 2 until the user confirms the chosen direction.

## Beat 2: Converge & Deepen Without Widening

Deepen the chosen direction without adding unrequested scope or far-future wishlist items.

### Question Triage & Plain-Language Discipline

Route every open question into one of three buckets before asking the user anything:

1. **Repo-resolvable facts** → look them up in first-hand files yourself; never ask the user.
2. **Experiment-resolvable technical choices** → never ask the user to guess; record them under `Open Technical Probes` with the exact metric or acceptance check for `/puquan-plan` or `/puquan-work` to test first.
3. **User-only decisions** (product tradeoffs, scope & forbidden zones, permission/ownership boundaries, external/destructive redlines) → ask **one decision at a time** (bundle at most 2–3 quick context questions only when gathering initial background). Strip internal implementation jargon that does not change what the user experiences or maintains (same plain-consequence standard as [`../plain-decision/SKILL.md`](../plain-decision/SKILL.md)). Present `A / B / C` options with concrete real-world consequences, mark one recommended choice with its reason, and leave free-form room. Never silently fill defaults for user preferences.

### Four Anti-Drift Anchors

Lock these four concrete anchors before closing Beat 2:

1. **First-Hand Sources**: exact repo files, schemas, configs, or real samples that downstream planning and coding must start from.
2. **Scope & Forbidden Zones**: explicit non-goals plus directories, modules, or existing contracts that must remain untouched. When Forbidden Zones lock shared docs or contracts solely to avoid parallel-branch merge conflicts, note that shared authoritative docs must be reconciled once branches converge.
3. **Must-Stop Operations**: every destructive or out-of-repo action (data/file deletion, force/remote push, branch-protection or platform config switches, deployments, external messages, spend) explicitly tagged "stop and confirm before executing".
4. **Objective External Verification**: programmatic or empirical checks (tests, scripts, DB/API readback, baseline metrics) that prove done—plus the rule that completion criteria are never silently relaxed to claim success.

### Settled-Decision Provenance

Classify a choice as **settled** only when a concrete tradeoff or alternative was surfaced and the user decided:
- `settled: user-directed — over <rejected alternative>: <one-line reason>` (user chose between or against options)
- `settled: user-approved — over <rejected alternative>: <one-line reason>` (you proposed with tradeoffs shown, user accepted)

Never label an unexamined agent assumption as settled, and never re-ask an already settled decision unless new codebase evidence invalidates it.

## Step 3: Self-Check, Unified Contract & Handoff

Before outputting the final contract, verify every check holds (if a user-only gap remains, ask it first instead of guessing):
- Every user-only decision was explicitly confirmed (zero silent defaults).
- Experiment-resolvable technical choices sit in `Open Technical Probes` rather than user guesses.
- First-Hand Sources, Forbidden Zones, Must-Stop Operations, and Objective Verification are concrete.
- Scope went deeper, never wider (zero unrequested features smuggled in).

Emit the **Requirements Contract** using the exact top-half headings consumed by [`../../engineering/puquan-plan/SKILL.md`](../../engineering/puquan-plan/SKILL.md):

```markdown
<!-- requirements-only: enrich via /puquan-plan before running /puquan-work -->
# <Feature / Initiative Title>

## Goal & Requirements
- **Objective**: Observable user or system outcome (still reads as the goal if the implementation changes).
- **Problem Frame**: Real problem and current starting point or blocker.
- **Requirements**:
  - `R1.` Concrete observable behavior (plus key acceptance example where conditional).
- **Settled Decisions**:
  - **<Decision>** (`settled: user-directed|user-approved — over <alternative>: <one-line reason>`)
- **First-Hand Sources**: Exact repo-relative files, schemas, or real samples.
- **Scope & Forbidden Zones (Non-Goals)**: Explicit exclusions and files/contracts that must stay untouched.
- **Must-Stop Operations**: Destructive or out-of-repo actions requiring explicit confirmation before execution (omit if none).
- **Open Technical Probes**: Experiment-resolvable choices to verify before locking implementation (omit if none).
- **Objective Verification**: Concrete programmatic/empirical checks; completion criteria may not be relaxed on blockers.
```

**Persist when earned**: keep small single-session scopes in chat; for multi-branch, risky, or cross-session work (or when asked), write this requirements-only contract to `docs/plans/YYYY-MM-DD-<slug>.md` (with no premature implementation units) as temporary execution scaffolding so `/puquan-plan` enriches the **same file** in place.

Close with a single-letter next-step choice:
- **A (Recommended)**: Continue straight into [`../../engineering/puquan-plan/SKILL.md`](../../engineering/puquan-plan/SKILL.md) (Fast-Path) to enrich this same contract/file in place with architecture, PR groups, and verifiable units.
- **B**: Stop here and keep the Requirements Contract for later.
- **C**: Scope is small and obvious — move straight to [`../../engineering/puquan-work/SKILL.md`](../../engineering/puquan-work/SKILL.md).

If the user replies **A**, read [`../../engineering/puquan-plan/SKILL.md`](../../engineering/puquan-plan/SKILL.md) and immediately execute its Fast-Path without re-asking settled WHAT questions.
