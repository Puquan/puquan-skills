---
name: setup-repo
description: "Set up a new or existing repository on the minimal capability baseline: executable quality gates, CI parity, tracker prerequisites, and a minimal root AGENTS.md. Run once before first use, or rerun to check missing capabilities without recreating pruned prose scaffolds."
disable-model-invocation: true
---

# Setup Repo

Configure a repository as a reliable working environment for humans and agents around one shared **capability baseline** (aligned with [`../rebuild-repo/SKILL.md`](../rebuild-repo/SKILL.md)): executable quality gates, CI parity, verified tracker prerequisites, and a minimal root `AGENTS.md`. Inspect first, present one coherent plan, and write only what the user approved.

## Operating rules

- **Preserve existing choices**: keep existing files, user edits, package managers, lockfiles, and toolchain decisions. Treat an uncertain repository as existing.
- **Capability baseline, not text scaffolding**: wire executable commands in manifests/task runners (`Makefile`, `package.json`, `justfile`) and keep root `AGENTS.md` minimal (target ~500 B–1.5 KB). Never create `docs/agents/workflow.md`, `docs/agents/issue-tracker.md`, `docs/agents/domain.md`, `docs/adr/`, nested `AGENTS.md`, or project-local skills by default—treat their absence as healthy, not drift.
- **Single source of truth**: derive commands from manifests and scripts actually present; never duplicate command lists, skill menus, or ADR policies into Markdown, and never invent product facts or historical rationale.
- **Idempotent convergence (`setup → rebuild → setup`)**: rerunning updates only confirmed baseline facts and reports missing capabilities or broken prerequisites without duplicating sections or re-introducing prose previously pruned by `/rebuild-repo` or `/no-prose`.
- **No unapproved side effects**: never install unapproved tools, commit, push, create tracker items, or enable CI schedules as a side effect.

## 1. Explore and classify

Inspect the repository root before proposing changes:

- **Git state**: root, current branch, default branch, remotes, and `git status --short`. Preserve unrelated dirty work.
- **Repo stage**: **new** means empty or nearly empty apart from Git metadata. Any source tree, established manifests, docs, CI, or conventions means **existing** (default to existing when unclear).
- **Instruction files**: root `AGENTS.md` / `CLAUDE.md` (distinguishing symlinks from independent files) and any pre-existing nested instruction files or `docs/agents/` files.
- **Project surface**: README, `.gitignore`, source layout, manifests, lockfiles, package-manager fields, runtime version files, and task runners (`Makefile`, `package.json`, `justfile`, etc.).
- **Quality gates**: formatter, lint, typecheck, boundary/dead-code checks, test suites (fast inner loop vs full), build/production verification, hooks, and CI configs. Record exact live commands and gaps.
- **Tracker prerequisites**: detect platform clues (`.github/`, `.gitea/`, `.gitlab-ci.yml`, remotes) and check whether the matching CLI (`gh`, `glab`, `tea`) is on `PATH` and authenticated for the target host.
- **Frontend surface (when present)**: UI framework, design tokens / global CSS entrypoints, shared UI primitive directories (`components/ui/`), frontend validators (`designmd lint`), and any existing `DESIGN.md`.
- **Documentation language**: updating an existing file preserves that file's language; new files follow the dominant language of existing canonical docs or explicit user choice (do not infer solely from chat or translate existing docs as a side effect).

## 2. Present the setup plan

Report concisely:

1. New or existing classification and evidence.
2. Existing authoritative files and toolchains that stay untouched.
3. Exact files or settings to create, update, or leave untouched.
4. Missing quality gates and the least disruptive tool for each, if any.
5. Missing CLI/auth prerequisites or external actions, listed separately as opt-in items.

Ask only for choices exploration cannot settle (e.g., stack/language/tracker on a new repo, or ambiguous self-hosted/multi-remote tracker on an existing repo). Stop and wait for approval before writing or installing anything.

## 3. Establish the repo baseline

### Minimal root instruction file (`AGENTS.md`)

- If one canonical file exists, update it in place (when `CLAUDE.md -> AGENTS.md` is a symlink, edit the target file). If both exist independently, keep established ownership and surface the duplication rather than merging silently. If neither exists, create `AGENTS.md` (add a `CLAUDE.md` symlink only if requested or required by the repo's harness).
- Keep root `AGENTS.md` concise—only facts tooling and code cannot express or auto-discover:
  - One-line project purpose (when known).
  - Non-obvious toolchain/runtime rules (pinned runtime versions, wrapper commands like `uv run --frozen` / `corepack pnpm --frozen-lockfile`).
  - Pointer to the single executable gate entrypoint (`Makefile`, `package.json`, etc.) plus the root-cause / no-bypass rule.
  - Established local runtime/debugging conventions (e.g., log location, doctor command, do not hijack dev server) when real and observed.
  - **Non-standard tracker note (only when applicable)**: 1–2 lines only for self-hosted/non-standard trackers (Gitea remote/owner/CLI `tea`, self-hosted GitLab MR workflow, non-default target branch, or local `.scratch/` tracker). Omit entirely for standard GitHub repos where `gh` and `git remote` already self-describe.
- Preserve existing `docs/agents/` or ADR files only if the repo already relies on them; never scaffold new `docs/agents/*`, skill routing tables, or `docs/adr/` directories (use `/write-adr` on demand only when an irreducible architectural tradeoff actually arises). Recommend `/rebuild-repo` if existing docs or nested `AGENTS.md` trees are bloated or drifted.

### README and ignore rules

- **New repo**: create a concise README with known purpose, prerequisites, setup, and the verified gate entrypoint. Omit unknown sections.
- **Existing repo**: preserve structure and voice; fix only confirmed stale setup instructions, broken links, or newly added commands.
- Add stack-appropriate `.gitignore` entries for dependencies, build output, local env files, and agent scratch state (`.scratch/` unless committed as a local tracker). Preserve project-specific exceptions; never paste a generic mega-template.

## 4. Establish quality gates and CI parity

Use the detected package manager or task runner as the single interface. Cover only capabilities relevant to the stack:

- formatting;
- lint;
- typecheck (where the language supports it);
- dead-code / module-boundary checks (where relevant);
- tests at existing seams (separating a fast targeted/diff-scoped inner loop from full verification when the suite is slow);
- build or production verification (when deployable).

For a new repo, configure the stack's conventional strict defaults. For an existing repo, prefer composing existing commands over replacing tools; never reformat the tree, relax rules, or freeze broad lint baselines to make setup green. Prefer hermetic local gates isolating external third-party walls at the system boundary via test-only adapters or HTTP stubs.

Expose these gates through one authoritative entrypoint (`Makefile`, `package.json` scripts, `justfile`, etc.) and mirror the exact same commands in CI when CI exists (`.github/workflows/`, `.gitea/workflows/`, `.gitlab-ci.yml`, etc.) or is approved. On self-hosted CI (e.g., Gitea Actions), verify runner images and offline/mirror constraints (note Gitea Actions falls back to `.github/workflows/` when `.gitea/workflows/` is absent). Add or update Git hooks only when a hook manager exists or is approved. Setup wires execution paths, not new policy—recurring-mistake hardening goes through `correct`.

## 5. Verify tracker prerequisites

- Confirm the active tracker (GitHub, GitLab, Gitea, local Markdown, or explicit external tracker). Self-hosted hosts often cannot be inferred from domain names alone: check `.gitea/`, `.gitlab-ci.yml`, CLI auth (`tea logins status`, `glab auth status`), or ask when ambiguous.
- If the required CLI (`gh`, `glab`, `tea`) is missing or unauthenticated, offer to help install it via the OS package manager/official installer and guide interactive login (never store tokens in repo files); otherwise note the agreed fallback in root `AGENTS.md`.

## 6. Configure frontend governance (when applicable)

Apply only when the repository has a substantial web/UI surface:

- **Code as source of truth**: design tokens (CSS variables / theme config) and shared UI primitives (`components/ui/*`) own concrete values and reusable mechanics.
- **Single check entrypoint**: wire frontend lint, typecheck, build, and style/accessibility commands (plus `designmd lint` when present) in `package.json` / task runner and CI—never duplicate commands in `AGENTS.md` or `DESIGN.md`.
- **No speculative local prose**: leave nested `frontend/AGENTS.md` and `.agents/skills/product-design/` uncreated by default until a real local boundary gap or durable UI judgment rule needs a home (via `/learn-taste` or `/rebuild-repo`).
- **Handle `DESIGN.md` conservatively**: preserve an existing `DESIGN.md` and wire its validator (recommend `/rebuild-repo` if it has drifted into dual-source tokens, wiring, or chat logs). On a new frontend repo, offer a concise `DESIGN.md` only as an explicit **opt-in**.

## 7. Verify and hand off

- Re-read every changed file and verify all documented paths and commands resolve.
- Run the quality gates covering modified files (and every advertised command on a new repo).
- Confirm a second setup pass would be idempotent—updating only owned baseline facts without duplicating sections or recreating absent prose scaffolds.
- Review `git status` and the final diff for unrelated changes or stray artifacts.

Report the new/existing path taken, files changed, exact checks and observed results, unconfigured capabilities, any remaining CLI install/login prerequisites awaiting user action, and any existing-repo findings better handled via `/rebuild-repo` (foundation/harness flaws, bloated custom gates/baselines, or retiring stale docs/ADRs).
