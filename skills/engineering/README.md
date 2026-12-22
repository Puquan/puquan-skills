# Engineering Skills

Daily software architecture, planning, red-teaming, issue-driven execution, code reviews, debugging, and code/test hygiene.

## Model-invoked

- **[code-review](./code-review/SKILL.md)**: Parallel multi-axis diff review (Standards + Spec + conditional Tests axis when tests or production behavior change, including WIP) with Scope Hygiene circuit-breaker, no-spec-immunity rule, seam/lifecycle checks, doc/plan retirement checks, and a 4-part test evidence ledger.
- **[codebase-design](./codebase-design/SKILL.md)**: Deep-module design vocabulary for interfaces, seams, and testability.
- **[correct](./correct/SKILL.md)**: Turn evidenced repeated mistakes into maintainable safeguards; enforce accepted rules or propose new ones before policy changes.
- **[diagnosing-bugs](./diagnosing-bugs/SKILL.md)**: Structured reproduction and hypothesis loop for hard bugs and regressions.
- **[pr](./pr/SKILL.md)**: Write clear, structured Pull Request descriptions.

## User-invoked

- **[puquan-plan](./puquan-plan/SKILL.md)**: Right-sized planning (chat brief, two-shape architecture sketch, or temporary `docs/plans/*.md` scaffolding with Goal Capsule, PR groups, seam contracts, and hard gates; Fast-Path from `/shape`).
- **[puquan-work](./puquan-work/SKILL.md)**: Execute single/multiple issues (`#133 #144`), `docs/plans/*.md`, or chat briefs—locking Inline / Parallel / Herdr worktree mode once at kickoff, then running autonomously with Hard Stop Gates, Cross-Seam checks, `code-review`, and plan retirement.
- **[to-tickets](./to-tickets/SKILL.md)**: Break ready PR groups from a plan into cold-start self-sufficient issues with plan anchors, seam contracts, proof bars, and blocking edges for team or worktree/Herdr execution.
- **[interrogate](./interrogate/SKILL.md)**: Adversarial red-team review of a code change, plan, or large architecture design using parallel isolated subagents (proof-only findings).
- **[write-adr](./write-adr/SKILL.md)**: Record, replace, or retire a high-bar ADR for an irreducible, hard-to-reverse architectural tradeoff that code, types, lints, and tests cannot express.
- **[comment-audit](./comment-audit/SKILL.md)**: Diagnose comment rot, guilty suppressions, and clustered architectural excuses (report-first, optional approved cleanup; delegates standing rules to `correct`).
- **[test-audit](./test-audit/SKILL.md)**: Diagnose test harness flaws, pyramid inversion, and low-signal tests via the two-edit behavior bar (report-first, optional approved cleanup; delegates standing rules to `correct`).
- **[no-prose](./no-prose/SKILL.md)**: Audit agent-facing prose and architecture/ADR docs, replace enforceable rules with executable checks, protect low-frequency runbooks/external sources, verify post-deletion reachability, and prune surviving text by blinded ablation.
- **[setup-repo](./setup-repo/SKILL.md)**: Set up a new or existing repo on the minimal capability baseline: executable quality gates, CI parity, tracker prerequisites, and lean root `AGENTS.md`.
- **[rebuild-repo](./rebuild-repo/SKILL.md)**: Audit an existing repo's foundations—test harness, environment parity, CI control plane, bloated custom gates, agent prose, and ADRs—and execute an approved subtraction-first staged rebuild converging on the minimal capability baseline.
- **[report-skill-issue](./report-skill-issue/SKILL.md)**: Report a real-world `puquan-skills` defect or design friction from any project as a sanitized, principles-aligned GitHub issue to `Puquan/puquan-skills`.
