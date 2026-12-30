---
name: review
description: Cross-model adversarial review and bounded fix-convergence loop for code diffs, PRDs, architecture designs, or skills using native multi-provider subagents or Herdr CLI bridges.
disable-model-invocation: true
---

# Review

Run independent, cross-vendor adversarial review—and optionally a bounded `Review → Triage → Fix → Re-Review` convergence loop—on any concrete artifact: **code diffs/PRs**, **architecture designs/PRDs**, or **skills/rules**. Only proven findings survive.

## 1. Frame Target & Scope Hygiene

1. **Pin the target and classify it**:
   - **Code**: `git diff --merge-base <base>` plus untracked files (`git ls-files --others --exclude-standard`), or named PR/files. Verify `<base>` resolves and diff is non-empty.
   - **Design / PRD / Skill**: named document path(s) plus the live repository paths it touches.
2. **Scope Hygiene circuit-breaker (Code)**: inspect `git diff --stat` and commit log first. If the branch visibly mixes hundreds of unrelated bulk-formatting/cleanup files with core logic, emit `Blocker: Scope Contamination` and recommend splitting before spending cross-model tokens (continue only if the user explicitly asks to review the combined diff).
3. **Restate intent**: summarize the goal and hard invariants in 2–4 plain sentences (from conversation, linked issue/PRD, or prompt). If intent is unclear, clarify before fanning out.

## 2. Dynamic Runtime Probe & User Confirmation

Never hardcode stale model slugs. Before fanning out, silently probe what is actually available right now:

1. **Active host & vendor**: identify the current CLI and model vendor (e.g., Pi + Gemini, Antigravity + Gemini, Claude Code + Anthropic, Codex + OpenAI).
2. **Native cross-vendor capability**: check whether the current host's native subagent tool can select a **different vendor's** model directly (e.g., Pi with multiple configured providers).
3. **Herdr bridge availability**: check whether `$HC_TERMINAL_ID` is set and `hc` is in `PATH`; if so, run `hc templates` and `command -v claude codex agy pi opencode grok` to see live installed CLIs/templates.
4. **Saved user preference (optional)**: check `~/.agents/review-defaults.md` if present (read-only peek to pre-fill the recommended default—never write into business repos).

Unless the user already specified both reviewer and mode in their invoking prompt, ask **once** via the harness's interactive question tool (or concise numbered options when unavailable):

- **Q1 — Reviewer channel & seats** (pre-select the strongest detected **different-vendor** option or saved default as Recommended):
  - **1-seat Cross-Vendor Review** (routine changes): 1 strong different-vendor model/CLI via native multi-provider subagent OR Herdr CLI (user may pick Herdr even inside a multi-provider host if they prefer a specific CLI/subscription).
  - **2–3-seat Cross-Vendor Panel** (high-risk code, auth/RLS, schema, PRD/architecture): multiple independent seats—using **Identical Blind Brief** across distinct vendors for code diffs, or **Orthogonal Lenses** (Contract/Blast-Radius, Failure/Concurrency/Edge, Verification/Anti-Rot) for PRDs/designs or when vendor diversity is limited.
  - If the host is single-vendor locked AND Herdr is unavailable, state plainly that cross-vendor isolation is unavailable and offer orthogonal same-vendor fallback (explicitly tagged as single-vendor in the report).
- **Q2 — Mode**:
  - **Converge loop (`Review → Triage → Fix → Re-Review`, max 2 fix rounds)** *(Recommended for code)*
  - **Report-only adversarial red-team** *(Recommended for PRDs/designs, or read-only inspection)*

After the user's first custom choice (when `~/.agents/review-defaults.md` does not exist), offer once at the end to save their preferred reviewer mapping to `~/.agents/review-defaults.md` (if sandbox permissions block writing outside cwd, print the 3-line snippet instead of failing).

## 3. Fan Out Adversarial Reviewers (Evidence-Only Proof Bar)

- **Native channel**: spawn fresh-context subagent(s) with the chosen cross-vendor model; use isolated `git worktree` for committed code diffs so reviewers can run real repros without dirtying the working tree (built-in subagent worktree isolation starts from `HEAD` and cannot see uncommitted changes—for uncommitted diffs, create a temporary worktree with the scoped diff applied or pass the full diff to a read-only reviewer).
- **Herdr channel**: read [`references/herdr-bridge.md`](./references/herdr-bridge.md) and follow its exact `hc run --bg`, `first_message.sent`, `hc wait --children`, and `hc kill && hc rm` protocol.

Every reviewer brief must include the target, restated intent, any on-demand criteria triggered below, and these **non-negotiable proof rules**:

- **Code Proof Bar**: every `Blocking` finding must carry concrete proof—(a) an exact repro command + actual vs. expected output, (b) exact `file:line` proving broken caller, shared key/cache invalidation, lifecycle/lock ordering, contract/permission mismatch, or requirement violation (**Blast Radius**: trace past grep into shared keys, wire/DB contracts, and downstream consumers), (c) concrete test-reality proof (uncovered new public entry point, fixture bypassing real auth/isolation/triggers, or vacuous/tautological assertions; load Phase 0–1 criteria from [`../test-audit/SKILL.md`](../test-audit/SKILL.md) when the diff touches tests or production behavior), or (d) leftover superseded temp scaffolding/probes, guilty suppressions (see [`../comment-audit/SKILL.md`](../comment-audit/SKILL.md)), or cross-doc factual contradictions (see [`../no-prose/SKILL.md`](../no-prose/SKILL.md) Steps 1–2).
- **Design / PRD / Skill Proof Bar**: every `Blocking` finding must carry (a) exact `file:line` codebase evidence proving a premise contradicts real code, write-API schema, overwrite semantics, or permissions, (b) a step-by-step reachable counterexample (named actors, interleaved states, concrete payload), (c) a runnable scratch probe, or (d) dated primary-source contradiction for claimed external best practices. Generic advice ("add observability", "might not scale") is forbidden.
- **No Spec Immunity**: even if an upstream PRD or doc calls for a broken contract, fake fixture, or keeping superseded scaffolding, report the real defect at full severity.
- **Strict Blocking Bar**: separate **`Blocking`** (proven defects breaking behavior, contracts, security, tests, or factual truth) from **`Non-Blocking Notes`** (style, subjective refactors, pre-existing base issues). Non-blocking notes never trigger fix rounds. `"No verified findings"` is a valid result.

## 4. Lead Hostile Triage (You Own the Verdict)

Before editing anything or reporting done, independently verify every reported `Blocking` finding:
- Re-run code repro commands or inspect every cited `file:line` and caller trace yourself.
- Merge duplicate findings sharing one root cause (note multi-seat convergence).
- Drop unproven claims, style opinions, speculative future risks, and pre-existing base bugs ruthlessly; record the drop count and reason per seat.

If running **Report-only** OR **0 verified Blocking findings survive** → clean up spawned terminals/worktrees and present the concise verdict report. Done.

## 5. Bounded Convergence Loop (`Fix → Delta Re-Review`)

Run only in **Converge loop** mode when verified `Blocking` findings > 0:

1. **Contract-Conflict Hard Stop**: if fixing a verified `Blocking` finding reveals an irreconcilable conflict between user intent and an existing API/DB/permission contract—where the only "fix" without changing contracts is silently dropping a requirement or writing a dangerous workaround—**stop immediately, clean up, and ask the user in plain language**.
2. **Fix with full engineering discipline**:
   - For code: trace every caller and downstream consumer of any modified shared key, contract, or state seam; add or strengthen targeted regression test(s) proving the defect; re-run authoritative repo checks (tests, typecheck, lint, build).
   - For docs/PRDs: fix factual/technical defects directly; stop and ask on any product tradeoff.
3. **Delta Re-Review (Round 2+)**: send only the **original verified Blocking list + the fix commit/diff** back to the cross-vendor reviewer(s) (reusing a live Herdr reviewer terminal or spawning fresh if closed). Brief strictly: verify each original Blocking item is genuinely closed with regression proof, and hunt ONLY for **new defects, seam regressions, silent spec drops, or workarounds introduced by the fix**—never reopen style debates. Escalate back to full review only if the fix redesigned a major boundary.
4. **Hard Convergence Caps & Circuit-Breakers**:
   - **Maximum 2 fix rounds (3 review passes total)**.
   - **Immediate stop & escalate to human** if: verified `Blocking` count fails to strictly decrease, the same root cause survives 2 attempts (`2-Strike`), a fix introduces new high-severity regressions, or a contract conflict surfaces.
5. **Mandatory Cleanup & Report**: destroy every temporary Herdr terminal you spawned (`hc kill <t> && hc rm <t>`) and remove temporary worktrees. Output: target & intent, reviewers/channel used (noting single-vendor fallback if any), rounds run, verified findings fixed (or remaining blockers on circuit-break), dropped claims per seat, and verification commands run.
