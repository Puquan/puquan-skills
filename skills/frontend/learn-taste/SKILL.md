---
name: learn-taste
description: Route a session's design corrections to the narrowest durable layer—code primitives, lint checks, local AGENTS.md, or judgment-only DESIGN.md / project skills.
disable-model-invocation: true
---

# Learning Taste

Every correction a user makes is taste the agent didn't have. If it isn't captured durably, the next session repeats the mistake. This skill extracts those corrections and routes each one to the **narrowest layer that can reliably enforce it**—avoiding append-only prose that drifts from code.

It does one thing: capture durable rules and checks. It never edits component code without approval, and it never invents taste the user didn't express.

## Hard Rules

1. **Only the user's taste.** Every item traces back to something the user said, edited, or confirmed. Never add a rule because it seems like good practice.
2. **Never invent a why.** If the user gave no reason, propose one marked *inferred* and get it confirmed before writing. A wrong why misleads future agents into over-extending the rule.
3. **Propose, then stop.** Present every candidate with its target layer and write only what the user approves.
4. **Land at the narrowest enforceable layer (one owner per rule).** Reusable visual/interaction mechanics belong in tokens, shared CSS, or UI primitives; mechanically checkable violations belong in lint rules or tests; exact check commands belong in `package.json` or the repo task runner (`Makefile`, etc.); local directory pointers belong in the nearest `AGENTS.md` / `CLAUDE.md` only when a real local boundary needs one. Design prose is the **last resort**: conditional UI judgment and named anti-patterns go into `.agents/skills/product-design/SKILL.md`; `DESIGN.md` owns only cross-surface visual identity and is **left untouched by default** unless the user confirms a whole-product visual direction change. If a candidate conflicts with an existing owner, stop and ask the user to decide.
5. **Match abstraction to the destination.** Write for an agent that wasn't here—no "like we discussed" or "the card from earlier". Keep `.agents/skills/product-design/` and `DESIGN.md` at the design-judgment level (component classes, scenarios, interaction semantics, why); keep authoritative file paths and internal CSS `@layer` / class pointers in the nearest `AGENTS.md`, and regexes/commands in checks or `package.json` / the repo task runner.
6. **Respect the target document's contract; no conversation logs.** Before editing any existing doc, inherit its location, language, section structure, prose style, and validator rules (e.g. `designmd lint`). Never insert dated quote comments (`<!-- YYYY-MM-DD: "..." -->`) or forced English `Why:` prefixes—Git history owns provenance.

## Workflow

### Phase 1: Collect corrections

Read the current conversation from the first turn. If the user names earlier sessions and local session transcripts are accessible, read those too.

Explicit corrections are the minority. Look for all five signals:

| Signal | Example | What it tells you |
| --- | --- | --- |
| Explicit correction | "No, semi-transparent shadow, not a border" | The rule, often with the why |
| Silent edit | User changed `duration: 400` to `200` in a file you wrote | Your default was wrong and their value is the rule. Find these through notices that a file changed outside your edits, or by diffing a file against what you last wrote |
| Repeated nudge | "Smaller." → "Still too big." → "Ok" | Your default was off by the total distance. Record where they landed, not the steps |
| Revert or rejection | "Undo that", picking variant B over A, deleting something you added | What not to do. The why is usually missing, so it goes to Phase 3's questions |
| Confirmed non-obvious choice | "Yes, keep the icon outside the button" | A choice a fresh agent might not repeat. Record it only if a fresh agent would plausibly do otherwise |

For each one, capture the user's exact words (or the diff), what you had done, what they wanted instead, and any reason they gave.

Skip what isn't taste: functional bugs, content specific to one screen ("the headline should say Pricing"), and corrections to your understanding of the task.

**Completion criterion:** every turn has been read, and every correction is listed with its source quote or diff.

### Phase 2: Scout & Filter

First, locate the repository's existing design and governance surfaces (do not assume repo root):
- Existing `DESIGN.md` (anywhere in the repo, e.g. `frontend/DESIGN.md`) — note its language, section order/names, prose style, frontmatter, and any configured validator (e.g. `designmd lint`).
- Scoped and root `AGENTS.md` / `CLAUDE.md` files, and any project design skills.
- Design tokens / UI primitive directories and existing lint/check scripts.

Then walk every Phase 1 correction through this tree:

```
Would a fresh agent working on a DIFFERENT component in this repo make the same mistake?
├── No (one-off: this campaign's color, this page's layout) → Skipped
└── Yes
    ├── Is it a cross-project workflow or collaboration preference (not repo UI design)?
    │   └── Yes → Global rule (needs path; never route to project DESIGN.md)
    ├── Does an existing rule or check cover it?
    │   ├── Yes, and it says the same thing → The rule failed. Promote it to a check/primitive,
    │   │   or tighten the existing wording instead of adding a duplicate.
    │   ├── Yes, and it contradicts → Conflict. Show both; the user picks.
    │   └── No → continue
    ├── Is the root cause a missing shared token, stylesheet rule, or UI primitive?
    │   └── Yes → Primitive/refactor candidate (flag it; don't paper over with prose)
    ├── Can a violation be caught mechanically in code?
    │   └── Yes → Check candidate
    ├── Is it codebase wiring (authoritative style/primitive path or internal class/@layer pointer)?
    │   └── Yes → Scoped AGENTS.md / CLAUDE.md (keep exact check commands in package.json / task runner)
    └── Otherwise → Conditional design judgment → .agents/skills/product-design/SKILL.md
        (Only route to DESIGN.md if the user confirms a cross-surface visual identity change)
```

**Completion criterion:** existing docs/checks are scouted, and every Phase 1 correction ends as Skipped, Conflict, Global rule, Primitive candidate, Check candidate, Engineering wiring, or Design judgment.

### Phase 3: Generalize and find the why

Pick the narrowest level that would have prevented the mistake on the next, different component:

| Level | Example | Verdict |
| --- | --- | --- |
| Instance | "The pricing card gets a shadow, not a border" | Too narrow: it only protects this card |
| Class | "Raised surfaces (cards, popovers, menus) separate from the background with a subtle translucent shadow rather than a solid border" | Write this |
| Universal | "Never use borders" | Too broad: breaks inputs, dividers, tables |

If the same correction came up on two or more different components, that's evidence for the class level. If two levels both seem right, ask.

Write each rule decisively ("always", "never", concrete boundary), using softer wording only when the user framed it as a preference. Match details to the destination layer: design intent and semantic boundaries for `DESIGN.md`; exact class names, paths, and commands for `AGENTS.md` or checks.

Then the why. Use the user's reason when they gave one; otherwise draft the best candidate, mark it *inferred*, and put it in `Needs your answer`.

**Self-test before proposing:** read only the proposed rule/check and its why, then picture the original task. Would a fresh agent produce what the user wanted? If not, sharpen the boundary—or promote it to a check/primitive instead of adding more prose.

**Completion criterion:** every kept item has a generalization level, target layer, and a why marked as the user's or *inferred*.

### Phase 4: Decide where it goes

Route each item to the **highest-enforcement, lowest-drift** layer that fits:

| Layer | Destination | What belongs here | What does NOT belong here |
| --- | --- | --- | --- |
| **1. Primitive** | Design tokens, shared CSS, or UI primitives (`components/ui/*`) | Reusable visual/interaction mechanics that should exist once in code | Prose asking agents to re-implement the mechanic manually |
| **2. Check** | Lint rule, token restriction, or test | Mechanically detectable bans (raw hex, forbidden utility class/regex, disallowed property). Put the *why* and fix in the check's diagnostic message; keep the command in `package.json` / task runner | Duplicating the regex, class list, or script command into `DESIGN.md` or `AGENTS.md` |
| **3. Engineering wiring** | Nearest scoped `AGENTS.md` / `CLAUDE.md` (fallback: repo-root `AGENTS.md`) | Concise pointers to authoritative style/primitive paths, internal CSS `@layer` / class conventions, and where check commands live | Copying full check commands or dumping implementation wiring into `DESIGN.md` |
| **4. Design judgment** | `.agents/skills/product-design/SKILL.md` (default) · existing `DESIGN.md` (only for confirmed cross-surface visual identity changes) | Conditional UI/interaction judgment and named anti-patterns that code and checks cannot enforce (single-way reference to `DESIGN.md`; never restate it) | Token dumps already owned by CSS, internal class names, script commands, conversation logs |
| **5. Global preference** | User's global rules file (path confirmed by user) | Cross-project workflow or collaboration habits (e.g. comparing visual options in an interactive HTML page) | Project `DESIGN.md` or project design skill (never fall back here) |

Rules when writing design judgment:

- **Default to `.agents/skills/product-design/SKILL.md`, not `DESIGN.md`.** If the repo has no project design skill yet, create a single-file `.agents/skills/product-design/SKILL.md` using [`references/product-design-seed.md`](./references/product-design-seed.md) (do not pre-create `references/` until a topic exceeds ~40 lines and applies only to a subset of UI tasks), and propose adding one explicit trigger pointer in the repo-root or frontend `AGENTS.md` so all harnesses load it reliably.
- **Leave `DESIGN.md` untouched by default.** Propose editing `DESIGN.md` only when the correction changes cross-surface visual identity or global style direction. When editing an existing `DESIGN.md`, prefer revising/merging an existing section over appending bullets, and inherit its language, section order, frontmatter, and validator contract (e.g. Google `DESIGN.md` / `designmd lint`).
- **No conversation logs.** Weave the *why* naturally into the statement—never insert `<!-- YYYY-MM-DD: "..." -->` quote comments or forced English `Why:` prefixes.

### Phase 5: Report and stop

Present the report below, then stop.

### Phase 6: Write on approval

Write only the approved items and show the resulting diff.

- **Checks:** implement the check and run it across the codebase. If it flags existing code, report the count and ask whether to make it a warning/baseline or fix the violations—never edit component code without asking.
- **Primitive / refactor candidates:** do not edit component code inside `/learn-taste`; confirm whether the user wants a separate implementation step.
- **Validated `DESIGN.md`:** if the repo configures a validator (e.g. `designmd lint` or a `design:lint` script), run it after editing and report the result.
- **Global preferences fallback:** if the user approves (`write all`) without providing a global path, or the environment sandbox blocks writes outside the workspace, **never write the rule into the project's `DESIGN.md`**. State clearly that it was skipped due to missing path / sandbox restrictions, and output the concise rule text ready to copy-paste.

## Required Output Format

### Rules to add

| # | You said | Rule | Why | Where |
| --- | --- | --- | --- | --- |
| 1 | "no, semi-transparent shadow, not a border" | Raised surfaces separate from the background with a subtle translucent shadow rather than a solid border | Solid borders look flat and heavy; translucent shadows adapt cleanly across themes | `.agents/skills/product-design/SKILL.md › Visual & Layout Judgment` |
| 2 | "don't hand-write ring-2, use our focus class" | Focus styling uses the shared focus primitive in `styles/focus.css` | Keeps keyboard focus consistent without per-component drift | `frontend/components/ui/AGENTS.md` (pointer; check command in `package.json` / task runner) |
| 3 | "show visual options as an interactive HTML page" | Present multi-option visual choices as a single-file interactive HTML comparison using real project tokens | Avoids blind text-only design picks | `Global (needs path)` |

### Needs your answer

Each *inferred* why, ambiguous generalization level, and global rules path needed. One line each, with your recommendation.

### Conflicts

The existing rule, the new correction, and which one you'd keep.

### Make it a check

Each check candidate with its exact implementation (lint rule, script, or test), its diagnostic message, and what it would flag in the current codebase.

### Refactor into primitives (if any)

Repeated mechanics better solved by a shared token, stylesheet rule, or UI primitive than by documentation.

### Skipped

One line per skipped correction and why, so the user can override.

Close with: "Say `write all` or `write 1, 3`, and answer the questions above."

If the session had no taste corrections, say so in one line. That's a good result, not a failure.

## Invocation Variants

| Invocation | Behavior |
| --- | --- |
| `/learn-taste` | Current session, full workflow, stop at the report |
| `/learn-taste <sessions>` | Also read the named or most recent N session transcripts |
| `write all` / `write 1, 3` | Write the approved items from the last report |

For auditing or pruning existing drifted `DESIGN.md` or agent prose across a repository, use `/rebuild-repo` instead of this skill.
