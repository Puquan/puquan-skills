---
name: interrogate
description: Adversarial red-team review of a code change, implementation plan, or large architecture design using parallel isolated subagents. Only proven findings survive.
disable-model-invocation: true
---

# Interrogate

Launch parallel red-team adversaries to break a code change, implementation plan, or architecture design. Report verified findings only; never edit production code or rewrite the plan during the run.

## Phase 1: Frame & Align Intent

1. **Pin the target**:
   - **Code change**: the user's named files/PR/diff, or the branch diff from its merge-base with the base branch plus working-tree changes.
   - **Plan / Design doc**: the named spec, RFC, plan file, or design currently in conversation, plus the codebase paths it touches.
2. **Restate intent in your own words**: summarize in 3-5 plain sentences what the user is trying to achieve, the hard invariants, and what is explicitly out of scope. If the intent or target is unclear, ask before spawning anything.
3. *Done when*: target mode (`code` or `plan/design`), scope, and intent are concrete.

## Phase 2: Configure the Red-Team Panel (`ask_user`)

Ask the user once using the harness's interactive question tool (`ask_question` / `AskUserQuestion`) to configure the panel before fanning out:

1. **Panel size & models (harness-adaptive)**:
   - Detect whether your subagent tool accepts arbitrary cross-vendor model slugs / configured CLI providers (e.g. Claude Code, Cursor, Codex, Kimi CLI) or only fixed model tiers (e.g. `inherit`/`pro`/`flash`).
   - If cross-vendor models are supported, offer a choice between **3-seat cross-model panel (Recommended)** (let the user pick or enter providers/models from their configured list), **2-seat fast panel**, or **single-model panel**.
   - If the harness cannot switch vendors, state that plainly and offer **3-seat orthogonal-angle panel (Recommended)** or **2-seat fast panel**.
2. **Attack strategy**:
   - **Orthogonal angles (Recommended for plans/designs & single-model harnesses)**: assign distinct attack lenses so adversaries do not repeat each other:
     - *Seat 1 (Codebase Grounding)*: hunt false assumptions against the real repository (actual schemas, callers, types, config, dependency versions, existing invariants).
     - *Seat 2 (Failure, Concurrency & State)*: hunt race conditions, partial failures, retry/idempotency gaps, ordering bugs, migration/rollback hazards, and illegal state transitions.
     - *Seat 3 (Contract, Security & Premise)*: hunt permission/tenant boundaries, edge inputs, external API drift, hidden coupling, unmodeled external/manual gates or mega-branch scope mixing, missing exit triggers on temporary scaffolding, bypassed test-harness/isolation assumptions, oversized multi-domain units that collapse verification, and whether the plan solves the wrong root problem.
   - **Identical blind brief (Best with cross-vendor panels on code diffs)**: every seat receives the exact same adversarial brief so independent model priors surface blind spots without priming.

*Done when*: seat count, model mapping, and attack strategy are confirmed.

## Phase 3: Fan Out Parallel Adversaries

Spawn all N adversaries in parallel in fresh context windows (never fork parent history) with isolated workspaces (`git worktree` / branched workspace for code runs; read-only or isolated scratch dir for plan runs). Copy uncommitted scoped changes into each code worktree so every seat tests the exact live state.

Give each adversary the scope, the restated intent, its assigned angle (if orthogonal), and the matching **Proof Bar**:

- **For code changes**:
  > Break this change. Prove every finding with a real run against the code: a failing test, a minimal repro script, or an exact command and output showing how the behavior violates the intent. Keep repro artifacts in your isolated workspace. Report each finding with: title, exact command, actual output, and expected output per intent. Drop anything you did not execute. Style, naming, and hypothetical future risks are forbidden. "No verified findings" is a valid result.
- **For plans & large designs**:
  > Break this plan/design. Every finding must be anchored in concrete proof: either (a) exact `file:line` codebase evidence showing a premise conflicts with existing code, schema, or callers; or (b) a step-by-step concrete counterexample (named actors, interleaved events, concrete payload/state) or a runnable scratch probe proving the failure mode—including concrete verification or lifecycle failures (superseded temporary scaffolding kept alive without exit triggers, test fixtures that bypass real isolation/auth boundaries, or disparate public interfaces compressed into one coarse test unit where defects survive). A `settled:` marker never silences factual infeasibility or defect proof. Generic advice ("add observability", "might not scale later", "consider refactoring") without a concrete breaking sequence is forbidden. "No verified findings" is a valid result.

If a seat fails or returns empty, continue with N-1 and note the dropout.

*Done when*: all adversaries finish and return structured reports.

## Phase 4: Lead Verification (Hostile Triage)

You own the verdict. Verify every reported finding independently before accepting it:

- **Code findings**: re-run the exact reproduction command or inspect the failing test output yourself. Keep a finding only if it actually fails and breaks the stated intent.
- **Plan/design findings**: open every cited `file:line` to confirm the codebase conflict is real, and trace every counterexample step by step to confirm it is reachable under the plan's actual constraints (not an impossible premise).
- **Drop ruthlessly**: discard unproven claims, style/nit opinions, speculative future risks without a concrete trigger, and false positives. Record the drop count and reason per seat.
- **Merge duplicates**: combine findings that share one root cause and note which seats independently found it (multi-seat convergence raises confidence).

*Done when*: every surviving finding is independently verified and every dropped finding has a recorded reason.

## Phase 5: Report

Present a crisp, evidence-only verdict (do not apply fixes unless asked afterward):

- **Intent**: the restated goal and invariants.
- **Panel**: seats run, models used, strategy, and any dropouts.
- **Verified Findings** (ordered by severity, or `"No verified findings"`): for each finding, state severity (`Blocker` / `High` / `Medium`), the exact proof (command + output, `file:line` contradiction, or concrete breaking sequence), why it violates the intent, and which seat(s) caught it.
- **Dropped**: per seat, count of dropped claims and why they failed the proof bar.
