---
name: report-skill-issue
description: Report a real-world puquan-skills defect or design friction from any project as a sanitized, principles-aligned GitHub issue to Puquan/puquan-skills.
disable-model-invocation: true
---

# Report Skill Issue

Capture a real-world failure or design friction encountered while using a `puquan-skills` skill in another repository, align the root-cause analysis against `puquan-skills/AGENTS.md`, and submit a clean GitHub issue to `Puquan/puquan-skills`.

## Operating Rules

1. **Read principles from the single source of truth.** Never guess `puquan-skills` philosophy from memory. Resolve this skill's real directory (following symlinks via `realpath`) to locate the local `puquan-skills` repo root and read its `AGENTS.md`, the affected skill's `SKILL.md`, and its `upstreams.json` entry. If the local checkout is unavailable, fall back to a read-only GitHub fetch (`gh api repos/Puquan/puquan-skills/contents/AGENTS.md --jq '.content' | base64 -d`). If both are unreachable, state clearly that `AGENTS.md` could not be loaded and proceed with factual reporting only.
2. **Diagnose architecture & anti-rot first—never default to "add more prose".** Distinguish root cause from surface symptoms. Explicitly evaluate whether the right fix is: (a) **deleting or simplifying** an over-constraining workflow/rule, (b) moving a check into an **executable script / repo gate**, (c) tightening **cross-model verification / circuit-breakers**, or (d) truly a minimal targeted skill edit (preferring net subtraction over appending defensive clauses). Frame 1–3 open discussion directions rather than prescribing a patch from inside a business repo.
3. **Mandatory sanitization.** Strip all business-repo secrets, proprietary product names, internal domains, private paths, customer data, and real copy. Replace them with minimal, faithful placeholders that preserve the structural reproduction.
4. **Draft, stop, then submit.** Present the complete Issue title and Markdown body to the user and stop. Submit via `gh issue create -R Puquan/puquan-skills` **only** after explicit user approval. If `gh` is missing, unauthenticated, or network/sandbox-blocked, output the ready-to-paste Markdown instead.
5. **Never edit project or skill code.** This skill only gathers evidence, drafts the issue, and submits it on approval.

## Workflow

### Step 1: Capture the field evidence

Review the current session (and any diff or tool output from the skill run) and extract:
- Which skill was invoked (name and arguments, if any).
- The structural shape of the host project (e.g. monorepo, existing validators, CI gates)—abstracted without leaking private details.
- What actually happened: concrete bad output, unwanted file edits, missed defects, or workflow friction.

### Step 2: Load `puquan-skills` truth and diagnose root cause

Locate the `puquan-skills` repository root from this skill's real path (`<skill-dir>/../../..`):
- Read `AGENTS.md`, the affected `SKILL.md`, and its `upstreams.json` entry.
- Trace whether the failure stems from a broken workflow boundary, missing executable/cross-model check, outdated assumption, or prose bloat/sediment—and check which `AGENTS.md` invariant it violates.

### Step 3: Draft sanitized issue and stop

Match the user's conversation language (default: concise Chinese). Present the exact title and body:

```markdown
Title: <skill-name>: <concise root-cause summary>

## 背景与复现场景（已脱敏）
<Minimal project shape, active constraints/validators, and how the skill was invoked.>

## 实际副作用
<Concrete unintended edits, outputs, missed defects, or friction observed—no private code or copy.>

## 根因与原则冲突（对照 puquan-skills/AGENTS.md）
- **触发位置**：`<skill>/SKILL.md` 中具体章节或机制（以及 `upstreams.json` 关系）。
- **根因**：<Structural root cause beyond the surface symptom.>
- **优先处置维度**：<删减坏机制 / 转可执行脚本或机检 / 强化跨模型实证 / 极简净减法改词>
- **原则冲突**：<Which `AGENTS.md` invariant(s) this violates—or note if `AGENTS.md` was unavailable.>

## 待讨论方向
1. <Open design or architectural question to decide back in `puquan-skills`.>
2. <...>
```

End by asking the user to review for any remaining sensitive details and confirm whether to submit to `Puquan/puquan-skills`.

### Step 4: Submit on approval

After explicit approval:
- Run `gh issue create -R Puquan/puquan-skills --title "<title>" --body-file -` and report the created Issue URL.
- If submission fails (missing `gh`, auth error, or network restriction), report the exact blocker and keep the final Markdown ready to copy.
