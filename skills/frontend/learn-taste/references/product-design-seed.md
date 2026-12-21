# Project `product-design` Skill Seed

Canonical seed for creating or migrating a repo-local `.agents/skills/product-design/SKILL.md`. Referenced by `learn-taste` and `rebuild-repo`—do not duplicate this template elsewhere.

## Creation & Splitting Rules

1. **Start as a single file.** Create `.agents/skills/product-design/SKILL.md` only when the first durable UI judgment rule needs a home (never scaffold an empty directory up front).
2. **Split on demand only.** Do not pre-create `references/`. Move a topic into `references/<topic>.md` (e.g. `visual-judgment.md`, `interaction.md`, `copy.md`) only once that topic exceeds ~40 lines and applies to only a subset of UI tasks.
3. **Always wire an explicit pointer in `AGENTS.md`.** Not every agent harness auto-discovers `.agents/skills/`. Add one trigger line to the repo-root or frontend `AGENTS.md`:
   ```markdown
   - UI, interaction, or interface copy changes: read `.agents/skills/product-design/SKILL.md`.
   ```
4. **Exclusive scope (one owner per rule).**
   - `DESIGN.md` (if present) owns **cross-surface visual identity and baseline** (brand feel, global palette/type/scale direction). Reference it one-way; never restate it here.
   - Code primitives, CSS tokens, and linters own concrete values, internal class names, and checkable bans.
   - `package.json` / the repo task runner (`Makefile`, etc.) own exact check commands.
   - This skill owns **conditional, task- or surface-scoped design judgments and named anti-patterns** that code and linters cannot express.
   - If a proposed rule conflicts with `DESIGN.md`, a linter, or existing code, stop and ask the user to resolve ownership before writing.

## Seed Template (`.agents/skills/product-design/SKILL.md`)

Adapt the prose language to match the target repository's established documentation language. Omit empty sections.

```markdown
---
name: product-design
description: Project-specific UI judgment, interaction semantics, and anti-patterns. Use when changing user-facing layout, components, states, motion, or interface copy; skip for backend-only or non-UI work.
---

# Product Design Judgment

Project-local judgment rules that code primitives and linters cannot enforce.

- Cross-surface visual identity and baseline: see `<path-to-DESIGN.md>` (omit this line if the repo has no `DESIGN.md`).
- UI primitives, tokens, and check commands live in code and `package.json` / the repo task runner—do not duplicate them here.

## Visual & Layout Judgment

<!-- State: component class or scenario + decision boundary + why. No dated chat quotes or raw CSS class dumps. -->

## Interaction & States

<!-- Focus, loading, empty, error, destructive confirmation, and motion restraint rules. -->

## Named Anti-Patterns

<!-- Give recurring unwanted AI/UI patterns an explicit name and state what to do instead. -->
```
