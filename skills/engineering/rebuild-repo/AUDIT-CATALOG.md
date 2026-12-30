# Rebuild Repo Audit Catalog

Forensic probes for Step 1 of [`SKILL.md`](./SKILL.md). Run read-only checks against actual code, configs, Git state, and executed commands—treat prose claims in `AGENTS.md` or `README.md` as hypotheses to verify, and **question existing test harnesses, environment scripts, and custom gate scripts rather than assuming they are sound premises**.

## Axis 1: Foundations, Control Plane & Gates

### Test harness reality & pyramid health
- Inspect shared test fixtures, harness setup, DB/state helpers, and auth context code directly:
  - **Auth & tenant semantics**: flag fixtures that bypass the real permission or multi-tenant model (superuser DB roles, disabled RLS, skipped auth middleware, hardcoded admin claims) while tests purport to guard isolation or authorization.
  - **State & environment isolation**: flag shared mutable state across tests (leaked DB rows, caches, global singletons, order dependence) and missing hard guards separating test runs from local development databases or services.
  - **Cross-layer fidelity**: flag suites that routinely bypass routing, validation, serialization, or transaction boundaries to call internal helpers directly.
- Assess **test pyramid balance**: compare the footprint of heavy-mock unit tests against real-dependency contract/integration tests, and check whether authoritative integration/contract suites are excluded from CI due to unstable or non-hermetic fixtures.
- Trace **upstream production seams**: when heavy mocking or brittle fixtures recur across modules, identify whether production code forces it via hardwired global singletons, implicit state, or constructed-inside dependencies (surface as an **Architectural Prerequisite** rather than a test-only patch).

### Prod / Local / CI runtime parity & derived metadata
- Compare startup, DB migration, seeding, reset/cleanup, container topology, and config-loading paths across production, local development, and CI. Flag parallel hand-maintained implementations that drift silently.
- Inspect hand-maintained lists (cleanup table lists, schema/entity inventories, route/policy tables) that duplicate system or schema metadata and drift whenever new models or routes are added—flag where runtime/schema introspection or a single source of truth should replace manual lists.

### CI control-plane closure, least privilege & forge alignment
- Compare Git remotes and tracker docs against present CI configs (GitHub Actions, GitLab CI, Gitea Actions, Buildkite, etc.). Flag dead pipelines left over from a prior forge or missing pipelines on the active forge.
- When no remote or forge exists, explicitly report that gate authority rests solely on bypassable local hooks.
- Check whether CI runs every authoritative category relevant to the stack: format, lint, typecheck, boundary/dead-code checks, unit/contract tests, and build/package verification. Flag gates that exist only in local task runners or hooks.
- Check whether CI commands match local verification commands (no silent divergence in flags, scopes, or environment assumptions such as timezone or locale). In monorepos, also check for per-package CI drift, stale workspace definitions, or unsynced package lockfiles.
- **Control-plane closure**: check whether editing linter/typechecker configs, transition/allowlist files, or shared test harnesses—or adding a new directory, package, or module—can silently weaken or bypass CI checks (verify directory and package discovery is closed by default).
- **Workflow least privilege**: inspect CI workflow `permissions` / token scopes, secret exposure, and untrusted/fork PR trigger boundaries. Flag over-broad write tokens or secrets exposed to unreviewed PR code.
- Record forge-level governance gaps that repo files alone cannot enforce: branch protection on default/integration branches, required status checks, enforced merge strategy, and protected-path / codeowner rules covering the **entire control plane** (CI workflows, gate scripts, linter/type configs, allowlist/transition files, and shared test harnesses).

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

### Gate bloat, custom-checker sediment & transition scaffolding
- Inventory all custom AST/regex/repo-police scripts, their dedicated self-test suites (file count and LOC), and any legacy ratchet/count-baseline files (entry count and affected files). Treat bloated custom checkers and stagnant multi-module baselines as **maintenance liabilities**, not assets.
- Flag custom checkers or large baselines that should be **retired or deleted** because they mask an unfixed seam, enforce low-value prose, generate noisy false positives, or can be replaced by deleting a dead mechanism, tightening types, or enabling a standard tool.
- Inspect typechecker and linter configs for hand-enumerated file allowlists, weakened strictness modes, or uncovered source roots that let newly created files bypass checks.
- Check every grandfathered/exemption manifest: flag empty (zero-debt) transition lists whose helper scripts and ceremony were never retired, deleted baseline files still referenced by docs or scripts, and abandoned tool artifacts.

### Reproducibility, entrypoints, hooks, and secrets
- Check dependency and runtime reproducibility: missing or drifted lockfiles, unpinned core tools/dependencies, or local runtime-version files disagreeing with CI images.
- Verify documented setup, quickstart, and verification commands in `README.md` and task runners resolve to live targets; flag broken scripts, container entrypoints, or targets pointing to deleted paths.
- Inspect Git hooks and hook-manager configs for dead hardcoded machine paths, empty hook stages, diff-range bugs that silently skip checks (such as initial branch pushes), or slow duplication of CI checks. Flag any critical invariant protected only by bypassable local hooks (`--no-verify` or environment overrides) without server-side CI coverage.
- Check manifests and tool configs for leftover rot: stale template/fork package metadata, orphaned comments for deleted dependencies, stale path-scoped ignores pointing to nonexistent files, and configured analysis tools (dead-code, boundary, dependency checks) never wired into lint or CI.
- Scan for committed secrets or credentials (`.env` files, plaintext tokens in CI configs, hardcoded credentials in scripts or example configs); flag for rotation and removal as `Mechanical` reports without echoing secret values.

## Axis 2: Agent Prose, Carriers & Contradictions

Use the **active-check & foundation inventory** from Axis 1 when classifying whether a claim is already enforced or blocked by an architectural prerequisite. Evaluate guidance from a **current frontier-model capability perspective**—flag yesterday's crutches that constrain capable agents and docs that contradict live code.

### Inventory by context tier
- Inventory every agent-facing file with line count and UTF-8 byte size grouped into the four `no-prose` tiers—**Always-on** (root `AGENTS.md` / `CLAUDE.md`, `model-invoked` skill descriptions), **Path-scoped** (nested `AGENTS.md` / directory rules), **On-demand carriers** (`user-invoked` skills, `docs/agents/**`), and **Reference, runbooks & external sources** (`DESIGN.md`, `docs/engineering/**`, `docs/qa/**`, low-frequency runbooks, raw external specs). Distinguish symlinks from independent duplicates.
- Record per-tier byte totals, always-on root bytes, and deepest effective ancestor-chain bytes as an observational ledger (never sum across tiers to decide deletion).
- Flag meta-checkers or doc policies that institutionalize sprawl (e.g., enforcing a large mandatory list of nested instruction files or oversized prose budgets).

### Carrier necessity, stale AI crutches, and factual rot
- **Stale capability crutches**: flag skills, rules, or workflows that teach frontier models generic engineering (Git conflict resolution, generic TDD/refactoring choreography, rigid file-reading rituals) instead of project-specific knowledge—mark the whole carrier for retirement.
- **Redundant wrapper carriers**: flag project skills or guides that mostly duplicate `Makefile` targets, CLI `--help`, or an existing authoritative runbook—identify the few irreducible guardrails to fold into that single source of truth so the wrapper carrier can be retired cleanly.
- **Factual contradictions and multi-source rot**: spot-check surviving instructions, skills, and runbooks against live scripts, code, and configs; flag doc-vs-code lies (changed command side effects, renamed flags/paths, broken defaults) and duplicated multi-source rules drifting apart.

### Paper gates and prose classification
- Scan surviving instruction files, rules, and engineering guides for prohibitive/mandatory clauses and self-confessed enforcement gaps (prose admitting a rule is review-only, manual discipline, or lacks automated checks).
- Classify every claim into the three `no-prose` buckets:
  1. **Restates code, types, manifests, or active checks**: formatting settings already in tool configs, command cheat sheets duplicating manifests/task runners, directory trees, or product/UI behavior duplicated from code or specs.
  2. **Mechanically enforceable (paper gates)**: layer/import direction bans, prose-only allowlists of reverse edges, forbidden framework/API couplings, banned deprecated APIs, structural conventions, or checker bugs documented as prose warnings instead of fixed in code. Note for each whether it can be resolved cleanly via deletion, types, a standard linter, or a small deterministic behavior test—versus requiring a heavy custom script or hitting an unfixed architectural prerequisite.
  3. **Irreducible judgment or runtime boundary**: genuinely uncheckable tradeoffs, external contracts, or operational guardrails—candidates to keep concisely in one source of truth (escalate to unit-scoped ablation only if genuinely disputed).

### Frontend design-doc drift (`DESIGN.md`)
- Audit every `DESIGN.md` and frontend style guide against code-first governance:
  - **Dual-source token copies**: concrete color, spacing, typography, or motion values hand-copied from CSS/Tailwind themes without an automated single-source export (e.g. `designmd export`).
  - **Implementation wiring in `DESIGN.md`**: internal CSS class names, `@layer` rules, component file paths, regex bans, or `pnpm check:*` script names that belong in linters, `package.json` / task runner (`Makefile`, etc.), or concise pointers in a scoped `AGENTS.md` when needed.
  - **Mechanically checkable visual bans in prose**: prose forbidding raw hex values, specific utility classes, or banned properties without an enforcing lint rule.
  - **Conversation logs and patch sediment**: dated user-quote HTML comments (`<!-- YYYY-MM-DD: "..." -->`), append-only `Why:` lists, or session-specific tweaks—flag any unique rationale embedded in them so Wave 2 extracts it before deletion.
  - **Monolithic always-on `DESIGN.md`**: oversized files mixing cross-surface visual identity with conditional, task-specific UI judgment that should move into `.agents/skills/product-design/SKILL.md` (with an explicit `AGENTS.md` trigger pointer).

### Host, harness, and workflow leakage
- Flag host-specific or personal harness dumps committed into shared repo docs: local CLI configs, user-home or machine-specific paths, personal model-routing tables, or local-only agent catalogs.
- Flag redundant or stale `docs/agents/` scaffolds and instruction pointers: `workflow.md` / `domain.md` duplicating task runners or global skills, tracker docs pointing to a retired forge/CLI or restating standard `gh`/`glab` usage, outdated external skill-pack references, parent-directory cross-repo paths, broken local links, or duplicated skill/rule directories.

## Axis 3: ADRs, Process Sediment & Localized Hygiene Debt

Use the **active-check & foundation inventory** from Axis 1 to identify ADRs already absorbed by automated checks and to avoid treating systemic foundation flaws as localized hygiene debt.

### ADR health
- Inventory `docs/adr/` (and any context-scoped ADR roots): total files, total bytes, largest files, duplicate numbers, broken links, and status-format fragmentation. (Do not treat absent `docs/adr/` or absent `README.md`/`template.md` as a defect.)
- Flag ADR rot patterns:
  - **Superseded ADRs** still kept on disk (or local README rules preserving dead superseded files without a real compliance need);
  - **Absorbed ADRs** whose constraints are now fully enforced by code, types, schema, or checks;
  - **Feature specs / PRDs disguised as ADRs** (local UI tweaks, routine endpoints, or mega-specs) failing the three-part bar (`hard to reverse` + `surprising without context` + `real tradeoff`);
  - **Inline dated amendments** appended onto old ADRs forcing readers to reconcile obsolete and current rules;
  - **Missing `Enforcement`** pointers, or status fields mixed with rollout/deployment progress;
  - **Code-vs-ADR contradictions** (report explicitly without guessing which side is right).

### Process sediment and committed artifacts
- Inventory process plans (`docs/plans/**`), superseded incremental PRDs, old review notes, and one-off checklists: flag completed or aged plans/PRDs never folded into tests/code and deleted, while separating **low-frequency operational runbooks** and **non-regenerable external source artifacts** (compliance forms, raw partner specs) so they are not misclassified as dead agent prose.
- Flag unwanted committed artifacts: build outputs, unintended vendored or large binary blobs, session handoff notes, scratch files outside local trackers, and OS/editor residue.

### Localized test & comment debt (inventory only)
- Inventory totals and dominant patterns only—defer per-item diagnosis and bounded cleanup to `test-audit` / `comment-audit` in Wave 3 (after Wave 1 foundations are sound).
- Record unlinked skipped/disabled tests and localized pockets of mock echoes, private-detail coupling, or source-text introspection not already explained by an Axis 1 harness or seam flaw.
- Record raw comment-count budgets, guilty suppression clusters, and localized comment rot that conflate exempt public API docs with tautologies, stale explanations, or excuses.
