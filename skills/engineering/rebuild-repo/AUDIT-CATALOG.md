# Rebuild Repo Audit Catalog

Forensic probes for Step 1 of [`SKILL.md`](./SKILL.md). Run read-only checks against actual code, configs, Git state, and manifests—treat prose claims in `AGENTS.md` or `README.md` as hypotheses to verify.

## Axis 1: Gates, CI & Tooling

### Forge vs. CI reality
- Compare Git remotes and tracker docs against present CI configs (GitHub Actions, GitLab CI, Gitea Actions, Buildkite, etc.). Flag dead pipelines left over from a prior forge or missing pipelines on the active forge.
- When no remote or forge exists, explicitly report that gate authority rests solely on bypassable local hooks.
- Check whether CI runs every authoritative category relevant to the stack: format, lint, typecheck, boundary/dead-code checks, unit/contract tests, and build/package verification. Flag gates that exist only in local task runners or hooks.
- Check whether CI commands match local verification commands (no silent divergence in flags, scopes, or environment assumptions such as timezone or locale). In monorepos, also check for per-package CI drift, stale workspace definitions, or unsynced package lockfiles.
- Record forge-level governance gaps that repo files alone cannot enforce: branch protection on default/integration branches, required status checks, protected-path or codeowner rules guarding CI workflows and gate scripts from PR self-editing, and enforced merge strategy.

### False-green and fail-open checks
- Inspect every lint/check invocation in CI and full task-runner targets for working-tree diff flags (staged/changed-only modes) that scan zero files on a clean checkout and exit 0.
- Inspect custom check scripts for:
  - fail-open subprocess, parser, or config error handling that silently reports zero findings;
  - shallow file discovery (non-recursive directory globs or hardcoded file lists that miss subdirectories or newly added modules);
  - text/substring heuristics that pass on a single occurrence or comment instead of verifying every target structurally (e.g., via AST or type graph);
  - large unreviewed allowlists masking real coverage holes.
- Inspect standard linter and typechecker configs for silent weakening:
  - rules set to warning-only severity (without failing on warnings) when prose treats them as mandatory errors;
  - directory or test overrides that disable strictness or exclude test suites from typechecking;
  - missing standard rules whose bans are currently enforced only in prose (deprecated APIs, empty error handlers, unused suppressions, etc.).

### Reproducibility, entrypoints, hooks, and secrets
- Check dependency and runtime reproducibility: missing or drifted lockfiles, unpinned core tools/dependencies, or local runtime-version files disagreeing with CI images.
- Verify documented setup, quickstart, and verification commands in `README.md` and task runners resolve to live targets; flag broken scripts, container entrypoints, or targets pointing to deleted paths.
- Inspect Git hooks and hook-manager configs for dead hardcoded machine paths, empty hook stages, diff-range bugs that silently skip checks (such as initial branch pushes), or slow duplication of CI checks. Flag any critical invariant protected only by bypassable local hooks (`--no-verify` or environment overrides) without server-side CI coverage.
- Check manifests and tool configs for leftover rot: stale template/fork package metadata, orphaned comments for deleted dependencies, stale path-scoped ignores pointing to nonexistent files, and configured analysis tools (dead-code, boundary, dependency checks) never wired into lint or CI.
- Scan for committed secrets or credentials (`.env` files, plaintext tokens in CI configs, hardcoded credentials in scripts or example configs); flag for rotation and removal as `Mechanical` reports without echoing secret values.

### Transition scaffolding
- Inspect typechecker and linter configs for hand-enumerated file allowlists, weakened strictness modes, or uncovered source roots that let newly created files bypass checks.
- Check every grandfathered/exemption manifest: flag empty (zero-debt) transition lists whose helper scripts and ceremony were never retired, deleted baseline files still referenced by docs or scripts, and abandoned tool artifacts.

## Axis 2: Agent Prose & Paper Gates

Use the **active-check inventory** from Axis 1 when classifying whether a claim is already enforced.

### Inventory and sprawl
- Inventory every agent-facing file with line count and UTF-8 byte size: root and nested `AGENTS.md` / `CLAUDE.md` (distinguishing symlinks from independent duplicates), agent skill/rule directories (`.agents/**`, `.claude/**`, `.cursor/rules/**`, etc.), `docs/agents/**`, `DESIGN.md` (anywhere in the repo), and architecture/standards docs (`CODING_STANDARDS.md`, `CONTRIBUTING.md`, `docs/**`).
- Compute total always-on bytes, largest single instruction file, and deepest effective ancestor-chain bytes.
- Flag meta-checkers or doc policies that institutionalize sprawl (e.g., enforcing a large mandatory list of nested instruction files or oversized prose budgets).

### Paper gates and prose classification
- Scan instruction files, rules, and engineering guides for prohibitive/mandatory clauses and self-confessed enforcement gaps (prose admitting a rule is review-only, manual discipline, or lacks automated checks).
- Classify every claim into the three `no-prose` buckets:
  1. **Restates code, types, manifests, or active checks**: formatting settings already in tool configs, command cheat sheets duplicating manifests/task runners, directory trees, or product/UI behavior duplicated from code or specs.
  2. **Mechanically enforceable (paper gates)**: layer/import direction bans, prose-only allowlists of reverse edges, forbidden framework/API couplings, banned deprecated APIs, structural conventions, or checker bugs documented as prose warnings instead of fixed in code.
  3. **Irreducible judgment or runtime boundary**: genuinely uncheckable tradeoffs, external contracts, or operational guardrails—candidates to keep concisely, subject to blinded ablation when non-trivial.

### Frontend design-doc drift (`DESIGN.md`)
- Audit every `DESIGN.md` and frontend style guide against code-first governance:
  - **Dual-source token copies**: concrete color, spacing, typography, or motion values hand-copied from CSS/Tailwind themes without an automated single-source export (e.g. `designmd export`).
  - **Implementation wiring in `DESIGN.md`**: internal CSS class names, `@layer` rules, component file paths, regex bans, or `pnpm check:*` script names that belong in linters, `package.json` / `docs/agents/workflow.md`, or as concise pointers in the nearest scoped `AGENTS.md`.
  - **Mechanically checkable visual bans in prose**: prose forbidding raw hex values, specific utility classes, or banned properties without an enforcing lint rule.
  - **Conversation logs and patch sediment**: dated user-quote HTML comments (`<!-- YYYY-MM-DD: "..." -->`), append-only `Why:` lists, or session-specific tweaks—flag any unique rationale embedded in them so Wave 2 extracts it before deletion.
  - **Monolithic always-on `DESIGN.md`**: oversized files mixing cross-surface visual identity with conditional, task-specific UI judgment that should move into `.agents/skills/product-design/SKILL.md` (with an explicit `AGENTS.md` trigger pointer).

### Host, harness, and workflow leakage
- Flag host-specific or personal harness dumps committed into shared repo docs: local CLI configs, user-home or machine-specific paths, personal model-routing tables, or local-only agent catalogs.
- Flag stale `docs/agents/` and instruction pointers: tracker docs pointing to a retired forge/CLI, missing workflow routing, outdated external skill-pack references, parent-directory cross-repo paths, broken local links, or duplicated skill/rule directories.

## Axis 3: ADRs, Process Sediment & Hygiene Debt

Use the **active-check inventory** from Axis 1 to identify ADRs already absorbed by automated checks.

### ADR health
- Inventory `docs/adr/` (and any context-scoped ADR roots): total files, total bytes, largest files, missing `README.md` / `template.md`, duplicate numbers, broken links, and status-format fragmentation.
- Flag ADR rot patterns:
  - **Superseded ADRs** still kept on disk (or local README rules preserving dead superseded files without a real compliance need);
  - **Absorbed ADRs** whose constraints are now fully enforced by code, types, schema, or checks;
  - **Feature specs / PRDs disguised as ADRs** (local UI tweaks, routine endpoints, or mega-specs) failing the three-part bar (`hard to reverse` + `surprising without context` + `real tradeoff`);
  - **Inline dated amendments** appended onto old ADRs forcing readers to reconcile obsolete and current rules;
  - **Missing `Enforcement`** pointers, or status fields mixed with rollout/deployment progress;
  - **Code-vs-ADR contradictions** (report explicitly without guessing which side is right).

### Process sediment and committed artifacts
- Inventory process plans (`docs/plans/**`), old review notes, and one-off checklists: flag completed or aged plans never folded into authoritative docs/code and deleted.
- Flag unwanted committed artifacts: build outputs, unintended vendored or large binary blobs, session handoff notes, scratch files outside local trackers, and OS/editor residue.

### Hygiene baselines and test coupling
- Inventory totals and dominant patterns only—defer per-item classification and cleanup to `test-audit` / `comment-audit` in Wave 3.
- Record test-debt baseline counts, unlinked skipped/disabled tests, and suites visibly dominated by heavy mocking, private-implementation coupling, or source-text introspection.
- Check whether non-integration tests depend on live databases or external services in a way that keeps authoritative test suites out of CI.
- Record comment baseline counts or raw comment-count budgets that conflate exempt public API contract docs with tautologies, stale explanations, excuses, or guilty suppressions.
