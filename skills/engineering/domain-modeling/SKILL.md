---
name: domain-modeling
description: Build domain language (GLOSSARY.md) and maintain high-bar ADRs for irreducible architecture tradeoffs.
disable-model-invocation: true
---

# Domain Modeling

Build the project's shared vocabulary and preserve reasoning behind rare, irreducible architecture tradeoffs. Encode constraints in code shape, types, lints, or tests first; use ADRs only for what executable structure cannot express.

## File structure

Most repos have a single [bounded context](https://martinfowler.com/bliki/BoundedContext.html), in the DDD sense:

```
/
├── GLOSSARY.md
├── docs/
│   └── adr/
│       ├── README.md
│       ├── template.md
│       ├── 0001-event-sourced-orders.md
│       └── 0002-postgres-for-write-model.md
└── src/
```

If a `GLOSSARY-MAP.md` exists at the root, the repo has multiple contexts. The map points to where each one lives:

```
/
├── GLOSSARY-MAP.md
├── docs/
│   └── adr/                          ← system-wide decisions
├── src/
│   ├── ordering/
│   │   ├── GLOSSARY.md
│   │   └── docs/adr/                 ← context-specific decisions
│   └── billing/
│       ├── GLOSSARY.md
│       └── docs/adr/
```

Respect an established project layout. Setup may seed `README.md` and `template.md` without creating a numbered ADR. Otherwise create files lazily: a glossary when the first term is resolved, an ADR directory when the first decision needs recording.

Before writing, read the repo's `docs/agents/domain.md`, the relevant ADR root's `README.md`, and its `template.md` when present. Project-local rules and format take precedence over the bundled references.

## During the session

### Challenge against the glossary

When the user uses a term that conflicts with the existing language in `GLOSSARY.md`, call it out immediately. "Your glossary defines 'cancellation' as X, but you seem to mean Y. Which is it?"

### Sharpen fuzzy language

When the user uses vague or overloaded terms, propose a precise canonical term. "You're saying 'account': do you mean the Customer or the User? Those are different things."

### Discuss concrete scenarios

When domain relationships are being discussed, stress-test them with specific scenarios. Invent scenarios that probe edge cases and force the user to be precise about the boundaries between concepts.

### Cross-reference with code

When the user states how something works, check whether the code agrees. If you find a contradiction, surface it: "Your code cancels entire Orders, but you just said partial cancellation is possible. Which is right?"

### Update the glossary inline

When a term is resolved, update `GLOSSARY.md` right there. Don't batch these up: capture them as they happen. Use the format in [GLOSSARY-FORMAT.md](./GLOSSARY-FORMAT.md).

`GLOSSARY.md` is devoid of implementation details. It is not a spec, scratch pad, or repository for implementation decisions.

## Capture architecture decisions

### Structure first, ADR last

Encode invariants in types, module boundaries, lints, or behavior tests before writing prose.

Record an ADR only when code and tooling cannot reliably express the constraint or rationale **and** all three hold:

1. **Hard to reverse:** the cost of changing your mind later is meaningful.
2. **Surprising without context:** a future reader will wonder why the project works this way.
3. **The result of a real tradeoff:** genuine alternatives were considered and rejected for specific reasons.

If any condition is missing, skip the ADR. Routine fixes, conventions enforceable by lints/types, and local implementation choices do not qualify.

### Draft from evidence

Use explicit user choices, approved specs, commit or PR records, and observed constraints. Mark the record `Accepted` only when an authoritative project source approved the decision; otherwise use `Proposed` and report what needs approval.

For an existing project, record new decisions only as they occur. Backfill an old decision only when evidence establishes its actual context and rationale. Code shape alone establishes current behavior, not historical intent.

Use the project's `docs/adr/template.md` when present. Otherwise use the appropriate bundled template: [English](./references/adr/template.md) or [Chinese](./references/adr/template-zh.md), matching the repo's documentation language. The project's `docs/adr/README.md` owns any local maintenance variations.

### Replace or retire

When a decision changes, create the next ADR with `Supersedes: ADR-XXXX`. Explain the old direction and the evidence for replacing it, update references, and delete the superseded file after the replacement is recorded. Git retains the history.

Do not append dated revisions that force readers to reconcile obsolete and current decisions. If the project explicitly requires immutable ADRs, follow its local README and mark the old record superseded instead.

**Retire absorbed or obvious ADRs:** once types, lints, tests, or architecture fully enforce a decision—or the context is no longer surprising—delete the ADR instead of keeping duplicate prose beside executable checks (see [`../no-prose/SKILL.md`](../no-prose/SKILL.md)).

When code conflicts with an existing ADR, surface the conflict rather than silently rewriting either side. Determine whether the implementation drifted or the decision changed, then fix the code or record the replacement decision.

### Keep enforcement visible

When a type, lint, test, CI check, runtime guard, or script protects the decision, name it in `Enforcement` (`执行保障` in the Chinese template). If no mechanism exists, say so. When converting prose into a check is within scope, prefer doing so and retiring the ADR if the check and its diagnostic already carry the full explanation.
