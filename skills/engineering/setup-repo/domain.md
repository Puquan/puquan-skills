# Domain Docs

How agents locate and route this repository's domain language and architecture decisions.

## Read what the task touches

- Read the glossary for the relevant context. Use its canonical terms in issues, plans, code, and review comments.
- Read the ADRs that touch the area being changed. Start with the local `docs/adr/README.md` for ADR criteria, acceptance, replacement, and maintenance rules, and use its `template.md` when recording a decision.
- Read architecture and engineering docs for current constraints; use code and configuration as the authority for current behavior.

A missing glossary or numbered ADR needs no upfront scaffold. Setup may seed `docs/adr/README.md` and `docs/adr/template.md` without creating a decision record.

## Layout

Setup records whether this repository uses one domain context or several:

- **Single-context:** one glossary and one `docs/adr/` root.
- **Multi-context:** a glossary map points to context glossaries; system-wide ADRs live at the root and context-specific ADRs live beside their context.

Keep the actual paths and glossary-map location recorded here when the repository diverges from that default.

## Decision routing

Encode constraints in types, lints, or tests first. Invoke `/domain-modeling` manually only when clarifying domain terms or recording an irreducible architecture tradeoff that structure cannot express, and retire ADRs once code or checks fully enforce them. Follow the local `docs/adr/README.md` when present.
