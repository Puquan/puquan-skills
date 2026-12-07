---
name: eval-skill
description: Run change-scaled blinded evaluations and ablations for puquan-skills edits. Auto-triggers at the Light regression tier after skill description or behavior-rule edits; runs Full blinded ablation on explicit /eval-skill requests.
---

# Eval Skill

Measure whether a skill addition, edit, or pruning pass improves agent behavior—or introduces regressions—before promoting it.

## 1. Scale the eval to the change

| Change class | Eval tier | Trigger mode | Goal & scope |
| --- | --- | --- | --- |
| Typos, phrasing polish preserving behavior, link/README/manifest/watermark edits | **Skip** | — | Run `python3 scripts/check-skills.py` and `unittest` only. |
| `description` trigger edit or targeted runtime behavior rule edit | **Light paired eval** | Automatic (batched: at most once per commit/PR) or explicit | **Regression & sanity check** (not statistical proof of small gains): 1 representative task (+ 1 negative-control task if a `model-invoked` description changed), `baseline` vs `variant`, `k = 1–2`. |
| New skill, major rewrite, or pruning/ablation of a large skill | **Full blinded ablation** | **Explicit request or user opt-in only** | **Promote / Trim / Reject decision**: 1–2 representative real tasks (+ negative control if `model-invoked`), `baseline` / `variant` / `minimal` (or `no-skill`) arms, `k = 2–3` trials per cell. |

## 2. Isolation, skill injection, and blinding

- **Zero leak tokens**: never place `eval`, `test`, `judge`, `experiment`, `rubric`, `score`, `compare`, `benchmark`, `candidate`, or `arena` in any directory, branch, file, or prompt a candidate sees.
- **Organic prompts only**: write prompts like a real user stating a task goal—never meta-instructions or chain-eliciting cues ("list which skills or rules you used").
- **Real skill injection (never rely on inherited subagents for triggers)**:
  - **Trigger evals** (testing `description` recall or negative-control misfires) and **full-harness isolation**: place only that arm's skill version inside a sanitized fixture directory (`.agents/skills/<name>/` and/or `.claude/skills/<name>/`), isolate it from globally linked skills (clean `HOME` or harness isolation flags where supported), and launch a **fresh headless CLI session** rooted at that fixture directory. If the active harness cannot isolate global skills for headless runs, report `trigger eval: blocked by harness isolation` rather than simulating it with an inherited subagent.
  - **Execution-body evals** (comparing skill bodies once triggered): prefer the same isolated headless CLI run; if only subagent dispatch is available, copy the task fixture into a clean `/tmp/<project-slug>` directory outside this repo, provide only that arm's skill body inside the prompt/fixture, and state explicitly that trigger accuracy was not tested.
- **No cross-arm awareness or git leakage**: each arm works in its own fresh directory with zero visibility into sibling arms or this repo's git history. Never tell a candidate other arms exist.
- **Blind grading**: strip model names, branch names, commit SHAs, and candidate self-reports before grading; label arms neutrally (`Arm-1`, `Arm-2`).

## 3. Execution steps

1. **Frame and preregister.** Freeze arms, task prompts, deterministic checks, subjective rubric (3–6 criteria, only for dimensions checks cannot grade), exclusion rule, and decision bar **before** running any arm (Light: zero probe regressions and no obvious mis-trigger; Full: e.g., variant beats baseline on deterministic probes or by >= 2 rubric points with zero regressions).
2. **Pilot baseline once (Full tier, or unfamiliar task).** Run baseline once to rule out ceiling effects (already 100%, so no edit can prove gain) or broken fixtures. Adjust and refreeze before scaling up.
3. **Run isolated arms in parallel.** Execute fresh sessions on identical `(task, model)` cells. On Full tier, keep `k >= 2` trials and call gaps inside run-to-run spread **inconclusive** rather than forcing a winner.
4. **Audit adherence and contamination.**
   - Prefer headless CLI runs with structured JSON/event logs (or harness-exposed session transcript files inside the active run's log directory—never glob unrelated workspaces) to confirm treatment opened the skill and control had zero cross-arm reads.
   - If the active harness exposes only final subagent summaries with no tool/file trace, judge adherence strictly from observable artifact shape and explicitly record `transcript audit: unavailable (summary-only subagent)` in the scorecard.
   - When dropouts or non-adherence occur, report **intention-to-treat** totals across all assigned runs before any per-protocol slice.
5. **Grade deterministically first, then blind-judge subjectively.**
   - Run automated probes, tests, linters, or skill-bundled check scripts first. Skip subjective judging when deterministic checks already decide the verdict.
   - When subjective judgment is needed, prefer a blinded judge model from a **different vendor** than the generator. If no second vendor is available, fall back to a fresh-context same-model judge with **mandatory swapped-order A/B two-pass judging** (counting order flips as ties), check for **verbosity bias**, and flag `judge == generator` as a limitation in the scorecard.
   - Read every candidate output end-to-end yourself; resolve any disagreement with the judge before deciding.
   - For human-read prose or framing skills (`unslop`, `plain-decision`, `reframe`, `sharpen`, `pr`), present **blinded baseline-vs-variant pairs** directly to the user.

## 4. Report, verdict, and record

Report one concise scorecard:

1. **Scope & bar**: skill/diff under test, tier (`Light` / `Full`), execution mode (`headless CLI` / `subagent body-only`), arms, tasks, `k`, and preregistered bar.
2. **Results**: deterministic probe pass rates (`pass^k` / spread), blinded judge scores (noting order-flip ties, verbosity bias, or `judge == generator`), and byte/description-char delta.
3. **Adherence & caveats**: transcript audit status (`verified` / `unavailable`), negative-control misfires, trigger-isolation blocks, and intention-to-treat totals if any run failed.
4. **Blinded pairs** (whenever human-read prose or judgment quality is the target).
5. **Verdict**: **Promote**, **Trim** (exact sections to cut), **Reject**, or **Inconclusive** (what task or `k` would settle it)—plus any recurring failure mode to move into `scripts/` checks instead of prose.

**Persist the verdict in Git history:** record a 1–3 line eval summary (tier, probes, verdict, and caveats) in the commit message or PR description—never accumulate standalone eval report files in the repo.
