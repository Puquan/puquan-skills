# Agent Workflow

Use the lightest route that completes the request. Small, clear tasks can go straight to implementation; every stage below is optional unless its trigger applies.

## Routing

| Stage | Trigger | Entry point |
| --- | --- | --- |
| Clarify | Idea is rough or product behavior / scope remains ambiguous | `/shape` |
| Plan | Cross-module, risky, or multi-phase work needs an agreed shape | `/puquan-plan` |
| Decompose | Independent or dependency-linked slices will be delegated | `/to-tickets` |
| Execute | An issue, plan, or agreed brief is ready | `/puquan-work` |
| Review | A diff or PR needs an independent standards/spec review | `/code-review` |
| Harden | A mistake class has recurred with concrete evidence | `/correct` |
| Prune docs | Agent instructions, rules, skills, or ADRs feel bloated or stale | `/no-prose` |
| Rebuild repo | Existing repo gates, CI, agent docs, ADRs, or debt baselines have rotted | `/rebuild-repo` |
| Deliver | A PR body is needed | `/pr` |

Keep only rows whose skills are installed. Add repo-specific routes below this table rather than changing the meaning of the shared entry points.

## Quality gates

Run the gates that cover the changed surface, using the repository's configured package manager:

- Fast inner loop (changed lint / targeted test): `<fast-inner-loop-command-or-not-configured>`
- Format: `<format-command-or-not-configured>`
- Lint: `<lint-command-or-not-configured>`
- Typecheck: `<typecheck-command-or-not-configured>`
- Dead-code / boundary check: `<boundary-or-dead-code-command-or-not-configured>`
- Test (full): `<test-command-or-not-configured>`
- Build / production verification: `<build-command-or-not-configured>`

A gate is complete only when its command ran and its output supports the result. Report blocked or unconfigured checks instead of treating them as passes.

## Delivery

A completed unit has its intended behavior, verification evidence, and required review. Plans and review notes are process artifacts; encode lasting constraints in types, lints, or tests first, and invoke `/domain-modeling` manually only for domain terms or rare irreducible tradeoffs that structure cannot express.
