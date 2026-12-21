---
name: write-adr
description: Record, replace, or retire a high-bar Architecture Decision Record (ADR) for an irreducible, hard-to-reverse architectural tradeoff that code, types, lints, and tests cannot express.
disable-model-invocation: true
---

# Write ADR

Record reasoning behind rare, irreducible architectural tradeoffs—and retire ADRs once code or automated checks absorb them. Encode constraints in code shape, types, lints, or behavior tests first; use an ADR only for what executable structure cannot express.

## 1. Structure first, ADR last

Before writing an ADR, check whether the rule belongs in code instead:

- **Enforceable rule or convention** → encode it in types, module boundaries, lints, or behavior tests and skip the ADR.
- **Module-local "why"** (e.g., an external API quirk or local concurrency invariant tied to one entry point) → place a brief comment or contract-test explanation at that code boundary so editors see it automatically.

Write an ADR only when **all three** hold:

1. **Hard to reverse:** changing direction later carries meaningful migration or systemic cost.
2. **Surprising without context:** a fresh engineer or agent reading the code could plausibly "clean it up" or reverse it by mistake.
3. **Real tradeoff:** genuine alternatives were evaluated and rejected for concrete reasons worth remembering.

If any condition fails, explain which one failed and recommend the code/test/comment alternative instead of creating an ADR.

## 2. Draft from evidence

- Use explicit user decisions, approved specs, PR/commit records, or verified external constraints. Never backfill historical intent from code shape alone.
- Mark status `Accepted` only when an authoritative source or the user explicitly approved the decision; otherwise mark `Proposed` and state what needs approval.
- Respect an existing project ADR directory, numbering, language, and template when present (`docs/adr/` by default). Create `docs/adr/` lazily only when writing the first ADR—never pre-scaffold empty directories, `README.md`, or placeholder `0001` files.
- Match the repository's established documentation language. Use [references/template.md](./references/template.md) for English or [references/template-zh.md](./references/template-zh.md) for Chinese when no project template exists.

## 3. Keep enforcement visible, replace or retire

- **Enforcement:** name the exact type, lint, test, CI check, or runtime guard protecting the decision in `Enforcement` (`执行保障`), or state explicitly that none exists.
- **Replace:** when a decision changes, write the new ADR with `Supersedes: ADR-XXXX` explaining the evidence for the change, update live references, and delete the superseded file (Git retains history) unless the repo explicitly mandates immutable ADR archives. Never append dated inline amendments to old ADRs.
- **Retire:** when code, types, lints, or tests fully enforce an ADR—or its rationale is no longer surprising—delete the ADR rather than keeping duplicate prose beside executable checks.
- **Contradictions:** if live code conflicts with an existing ADR, surface the contradiction to the user instead of silently editing either side.
