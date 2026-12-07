# Architecture Decision Records

ADRs record why the project chose a consequential direction. Code remains the source of truth for current behavior; an ADR preserves the context, alternatives, and tradeoffs that code cannot express reliably.

## When to write one

Encode constraints in types, lints, tests, or module boundaries first. Create an ADR only when executable structure cannot express the rationale **and** all three hold:

1. **Hard to reverse:** changing the decision later carries meaningful cost.
2. **Surprising without context:** a future reader may otherwise "fix" a deliberate choice.
3. **A real tradeoff:** genuine alternatives were rejected for specific reasons.

Skip routine bug fixes, obvious conventions, and implementation details already clear from code. An existing project needs no bulk historical backfill; unknown rationale stays unknown.

## Create a record

- Copy `template.md` to `NNNN-short-title.md`, using the next available four-digit number. Numbers are never reused and existing records are not renumbered.
- Remove the `Supersedes` line when it does not apply. Drop optional sections that add no information.
- Use `Proposed` until the user or another authoritative project record approves the decision. An agent's recommendation alone is not acceptance.
- Keep the decision readable without opening the implementation. Link to code, tests, or external evidence rather than copying them.

## Replace or retire a decision

Create a new ADR with `Supersedes: ADR-XXXX` and explain why the old direction no longer holds. Update references to the old record, then delete it; Git retains its history. Do not append revisions that leave old and current rules active in one file.

When types, lints, tests, or architecture fully enforce a decision—or the context is no longer surprising—retire and delete the ADR rather than leaving duplicate prose beside executable checks.

When code contradicts an ADR, surface the conflict instead of silently rewriting either side. Establish whether the implementation drifted or the decision changed.

## Maintain the decision

Revisit an ADR when planning, implementation, or review touches its subject. Keep `Enforcement` current as types, tests, lints, CI, or runtime guards begin to enforce the decision. A missing check is a visible limitation, not a reason to invent one.

The numbered files in this directory are the record index. Read only those relevant to the current task; this README and `template.md` are guidance, not ADRs.
