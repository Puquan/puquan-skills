---
name: shape
description: Clarify a messy idea, unfamiliar domain, or pasted references into plain-language consensus using interactive questions and verified facts before building or writing a doc.
disable-model-invocation: true
---

# Shape

Turn a messy idea, unfamiliar tech stack, or pile of pasted references into clear, grounded consensus before writing code or formal docs. Never modify repository code or execute destructive/external actions during this skill. Match the user's conversation language naturally.

## Core Discipline

1. **Speak strictly in plain human language**: the user may be working outside their home domain (e.g., unfamiliar language, framework, or frontend craft). Translate every technical choice into concrete real-world scenarios and consequences (what the user experiences, what breaks, what gets harder to maintain; same standard as [`../plain-decision/SKILL.md`](../plain-decision/SKILL.md)). Explain unavoidable domain terms in plain words on first mention.
2. **Be empirical—never bluff "best practices"**:
   - **Codebase facts**: never guess existing behavior or ask the user to look up repo facts. Delegate heavy file/repo scouting to a read-only fresh-context subagent so this main conversation stays clean. When the task touches existing APIs, DB tables, auth/RLS, or shared state, require **verbatim contract facts** (`file:line`, actual request/response schema, overwrite vs. patch semantics, permission scope) in your internal grounding—never accept a shallow "route exists" summary. Keep raw `file:line`, function names, and field names internal during conversation; translate them into plain user-facing consequences unless the user asks for code details.
   - **External best practices & library choices**: when recommending tools, architectures, or industry best practices—especially in a domain the user does not know well—verify current primary sources (official docs, specs, benchmarks, or studies) via web search/docs lookup first, and **cite the concrete source and publication/version date**. If you are reasoning from tradeoffs without an authoritative source, label it plainly as an inference rather than a "best practice". Never sycophantically echo an unverified guess.
3. **Interactive step-by-step guidance**:
   - Route every open question before asking:
     - **Repo-resolvable facts** → look them up directly; never ask the user.
     - **Experiment-resolvable choices** → do not make the user guess; mark them as "test with a quick probe before committing".
     - **User-only decisions** (product tradeoffs, scope boundaries, risk tolerance, redlines) → ask via the harness's interactive question tool (or concise numbered options when unavailable), **one decision at a time** (or at most 2–3 independent background questions together). Put your recommended option first with concrete plain-language consequences.

## Workflow

### Step 1: Digest & Ground

1. Absorb all pasted references, links, screenshots, and user context. Run read-only repo/contract scouting (via subagent when broad) and any needed primary-source lookups first.
2. Restate in 2–4 plain sentences: **the goal**, **the real problem**, and **the verified starting point** (plus any immediate factual conflict you already spotted in existing code or schemas).
3. Ask the user to confirm alignment (`Accurate, continue` / `Adjust`) via the interactive question tool. If the request is already small, clear, and verified after grounding, jump straight to Step 3.

### Step 2: Open Up & Converge

- **When the direction is open or messy**: surface 2–4 real constraints or blind spots the user has not mentioned yet, compare **2–3 genuinely distinct directions** in concrete scenarios, take a clear stance (with dated sources where external practices apply), and settle the direction before drilling down.
- **Converge without artificial locks**: walk through the remaining user-only decisions until nothing consequential is left ambiguous. Explicitly separate:
  - **Hard Redlines**: things that must never break or happen (security/data/permission boundaries, irreversible/external actions that require confirmation before running).
  - **Soft Preferences**: preferences like "keep changes small" or "avoid changing existing API X if possible"—explicitly noting that if live implementation uncovers a real contract contradiction, execution must **stop and ask the user** rather than silently dropping requirements or building hacks.

### Step 3: Crisp Consensus & Flexible Handoff

Emit a compact, plain-language **Consensus Summary** in chat:
- **Goal & Key Decisions** (plain observable outcomes + user choices with one-line reasons)
- **Verified Facts & Constraints** (exact repo/contract anchors or dated external sources already checked; any remaining quick probes to run first)
- **Hard Redlines vs. Soft Preferences** (including any destructive/external actions requiring confirmation)
- **What "Done" Looks Like** (concrete observable behaviors and negative cases the user cares about)

Then ask the user via the interactive question tool how to proceed—never force an unnecessary intermediate plan file:
1. **Proceed directly to implementation** (stay in this clean conversation or dispatch a fresh worker/PR with the verified context).
2. **Persist as a durable project document** (PRD, Architecture Design, or ADR in its real repo home—writing only stable project truth, never temporary step-by-step checklists).
3. **Stop here** (keep the consensus in chat for later, or run `/review` on the persisted design/PRD).
