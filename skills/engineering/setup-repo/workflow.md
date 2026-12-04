# Agent Workflow

Use the lightest route that completes the request. Small, clear tasks can go straight to implementation; every stage below is optional unless its trigger applies.

## Routing

| Stage | Trigger | Entry point |
| --- | --- | --- |
| Clarify | Product behavior or important scope remains ambiguous | `/grill-with-docs` for decisions that should update domain docs; `/grill-me` for other open-ended interviews |
| Plan | Cross-module, risky, or multi-phase work needs an agreed shape | `/puquan-plan` |
| Decompose | Independent or dependency-linked slices will be delegated | `/to-tickets` |
| Execute | An issue, plan, or agreed brief is ready | `/puquan-work` |
| Review | A diff or PR needs an independent standards/spec review | `/code-review` |
| Harden | A mistake class has recurred with concrete evidence | `/correct` |
| Deliver | A PR body is needed | `/pr` |

Keep only rows whose skills are installed. Add repo-specific routes below this table rather than changing the meaning of the shared entry points.

## Decision capture

Read the glossary and ADRs relevant to the touched area. Whenever clarification, planning, implementation, or review settles, replaces, or conflicts with a consequential architecture decision, invoke `domain-modeling`; ADR creation is not owned by the interview stage alone.

An ADR may be drafted from observed discussion and evidence. Mark it `Accepted` only when the user or another authoritative project record approved that decision.

## Quality gates

Run the gates that cover the changed surface, using the repository's configured package manager:

- Format: `<format-command-or-not-configured>`
- Lint: `<lint-command-or-not-configured>`
- Typecheck: `<typecheck-command-or-not-configured>`
- Test: `<test-command-or-not-configured>`
- Build / production verification: `<build-command-or-not-configured>`

A gate is complete only when its command ran and its output supports the result. Report blocked or unconfigured checks instead of treating them as passes.

## Delivery

A completed unit has its intended behavior, verification evidence, and required review. Plans and review notes are process artifacts; fold lasting requirements into the appropriate PRD or engineering doc, lasting decisions into ADRs, and enforceable rules into code or tooling.
