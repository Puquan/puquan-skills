---
name: setup-repo
description: "Set up a new or existing repository for the agent workflow: repo instructions, README, quality gates, issue tracking, and optional domain docs. Run once before first use, or rerun to audit setup drift."
disable-model-invocation: true
---

# Setup Repo

Configure the repository as a working environment for humans and agents. This is a prompt-driven setup, not a fixed scaffold: inspect first, present one coherent plan, then write only what the user approved.

## Operating rules

- Preserve existing files, user edits, package managers, lockfiles, and toolchain choices. Treat an uncertain repository as existing.
- Keep `AGENTS.md` as a small routing layer. Put detailed workflow and optional domain rules in the referenced docs.
- Derive commands from manifests and scripts actually present. Never invent product facts, quality commands, or historical decision rationale.
- Use the repo's existing tools. Add a tool or dependency only when it fills an approved gap; use its package manager CLI and keep manifests and lockfiles consistent.
- Setup is idempotent. Rerunning updates owned blocks and reports drift without duplicating sections or resetting local choices.
- Do not commit, publish, create tracker items, or enable CI schedules as a side effect.

## 1. Explore and classify

Inspect the whole repository root before proposing changes:

- Git state: root, current branch, default branch, remotes, and `git status --short`. Preserve unrelated dirty work.
- Repo stage: **new** means empty or nearly empty apart from Git metadata. Any source tree, established manifests, docs, CI, or conventions means **existing**. When the distinction is unclear, use the existing-repo path.
- Instruction files: `AGENTS.md`, `CLAUDE.md`, symlinks, local overrides, and nested instruction files.
- Project surface: README, `.gitignore`, source directories, manifests, lockfiles, package-manager fields, and runtime version files.
- Quality gates: formatter, lint, typecheck, test, build, hooks, and CI configuration. Record exact commands and any gaps.
- Workflow: issue tracker configuration, installed skills, `docs/plans/`, and `docs/agents/`.
- Domain docs: glossary locations, `docs/adr/` and context-scoped ADR directories, existing templates, indexes, and architecture docs.

For an existing repo, distinguish observed facts from inferred intent. Use Git history or PR records when available; leave unknown historical rationale unknown.

Determine the documentation language before writing. Updating an existing file preserves that file's language. New files follow the dominant language of the canonical instruction file, README, and existing docs; an explicit user choice wins. A new repo with no language evidence includes this choice in the setup plan. Do not infer repo language from the current chat alone, and do not translate existing docs as a setup side effect. Use `-zh` seeds for Chinese and unsuffixed seeds for English where available. For another language or a seed without a matching variant, adapt the seed's prose while preserving commands, identifiers, and status values.

## 2. Present the setup plan

Report:

1. New or existing classification and the evidence for it.
2. Existing files and conventions that will remain authoritative.
3. Each file or setting to create, update, or leave untouched.
4. Missing quality gates and the least disruptive tool for each, if any.
5. External actions such as label creation, listed separately.

Ask only for choices exploration cannot settle. A new repo normally needs its intended stack and tracker; an existing repo usually needs confirmation only for consequential replacements or migrations. Do not proceed with writes until the user approves the plan.

## 3. Establish the repo baseline

### Instruction files

- If one canonical instruction file exists, update it in place. Preserve an existing `CLAUDE.md -> AGENTS.md` or equivalent symlink.
- If both exist independently, keep their established ownership and surface the duplication rather than merging them silently.
- If neither exists, create `AGENTS.md`. Add a `CLAUDE.md` symlink only when requested or required by the repo's existing harness setup.

Add or update one `## Agent workflow` block. Replace that block in place on reruns; preserve all surrounding content. Keep it to pointers like:

```markdown
## Agent workflow

- Work routing and installed skills: see `docs/agents/workflow.md`.
- Issue tracker: <one-line summary>. See `docs/agents/issue-tracker.md`.
- Domain docs: see `docs/agents/domain.md`.  # only when glossary/ADR docs exist or the user requested them
```

On GitLab, end the issue tracker summary with: `Write merge request (MR) descriptions with the \`pr\` skill.` Keep the instruction file to triggers and pointers, never full policy prose.

### README and ignore rules

- **New repo:** create a concise README containing the known purpose, prerequisites, setup, and verified quality commands. Leave out sections whose content is not known.
- **Existing repo:** preserve its structure and voice. Fix only confirmed stale setup instructions, broken links, or missing commands introduced by this setup.
- Add stack-appropriate `.gitignore` entries for dependencies, build output, local environment files, and agent scratch state. Preserve project-specific exceptions and any committed local-tracker files; do not paste a generic mega-template.

## 4. Establish quality gates

Use the detected package manager and existing scripts as the interface. Cover only capabilities relevant to the stack:

- formatting;
- lint;
- typecheck where the language supports it;
- dead-code / unused-export and module-boundary checks where relevant;
- tests at the project's existing seams (separating a fast diff-scoped / targeted inner loop from full verification when the suite is slow);
- build or production verification when the project has a deployable artifact.

For a new repo, configure the approved stack's conventional strict defaults. For an existing repo, prefer composing current commands over replacing tools. Do not reformat the tree, relax rules, or create a broad lint baseline to make setup green. Prefer hermetic local gates that isolate external third-party walls (external auth providers, hardware, remote APIs) at the system boundary via test-only adapters or HTTP stubs rather than live external services.

Document one exact command per available gate (plus any fast inner-loop command) in `docs/agents/workflow.md`. Add or update hooks only when a hook manager already exists or the user approved one. Mirror the same commands in CI when CI exists (`.github/workflows/`, `.gitea/workflows/`, `.gitlab-ci.yml`, etc.) or the user approved a new pipeline; otherwise leave CI absent and report it. On self-hosted CI such as Gitea Actions, verify runner images and offline/network constraints rather than assuming GitHub-hosted actions work unchanged (note that Gitea Actions falls back to `.github/workflows/` when `.gitea/workflows/` is absent). Setup establishes execution paths, not new project policy: repeated-mistake hardening and new lint rules go through `correct` with their own evidence and approval gates.

## 5. Configure work tracking and routing

Choose the tracker from the remote and existing configuration:

- GitHub, GitLab, Gitea, local Markdown, or an explicitly described external tracker.
- Self-hosted hosts (Gitea, self-hosted GitLab) cannot always be inferred from the remote domain alone: check `.gitea/`, configured CLI logins (`tea logins list`, `glab`), or ask the user when the host or primary remote is ambiguous.
- If the chosen tracker's CLI (`tea`, `gh`, `glab`) is missing (`command -v <cli>`), ask the user whether to install it (or fall back to REST API / local Markdown) instead of installing without approval or failing silently.
- Write `docs/agents/issue-tracker.md` from the matching seed template in this skill folder ([issue-tracker-github.md](./issue-tracker-github.md), [issue-tracker-gitlab.md](./issue-tracker-gitlab.md), [issue-tracker-gitea.md](./issue-tracker-gitea.md), or [issue-tracker-local.md](./issue-tracker-local.md)).
- Write `docs/agents/workflow.md` using [workflow.md](./workflow.md) as the seed. Include only installed skills and replace every placeholder with a verified repo command or an explicit `not configured`.

The default route is clarification when needed, right-sized planning, optional ticket decomposition, execution with verification and review, then PR or delivery. Do not force every task through every stage.

## 6. Configure domain docs (optional)

Do not scaffold `docs/adr/` or `docs/agents/domain.md` on every repository by default. Configure them only when the repo already has glossary/ADR docs or the user explicitly asks for them.

When configuring domain docs, default to a single [bounded context](https://martinfowler.com/bliki/BoundedContext.html) (one glossary and `docs/adr/`). Offer a multi-context layout only when the repository has real bounded contexts, not merely multiple packages. Record the chosen layout and consumption rules in `docs/agents/domain.md` using [domain.md](./domain.md).

If the user explicitly wants ADR scaffolding, seed each configured ADR root from `../domain-modeling/references/adr/`: use [README.md](../domain-modeling/references/adr/README.md) and [template.md](../domain-modeling/references/adr/template.md) for English, or [README-zh.md](../domain-modeling/references/adr/README-zh.md) and [template-zh.md](../domain-modeling/references/adr/template-zh.md) for Chinese, copying to `docs/adr/README.md` and `docs/adr/template.md` only when absent. Never create a placeholder `0001` or backfill historical rationale from code shape alone.

For an existing ADR root, preserve its custom rules and template. Report duplicate numbers, broken supersession links, conflicting current decisions, and missing local guidance. Renumbering, merging, deleting, or rewriting historical ADRs requires separate explicit approval.

## 7. Verify and hand off

- Re-read every changed file and confirm the documented paths and commands resolve.
- Run the quality gates that cover the files changed. For a new repo, run every command advertised in the README and workflow doc before calling it verified.
- Confirm a second setup pass would update the same owned blocks without duplication.
- Review `git status` and the final diff for unrelated changes and generated artifacts.

Report the new/existing path taken, files changed, exact checks and results, unconfigured capabilities, and any existing-repo findings left for a separate migration. Mention `/puquan-plan`, `/to-tickets`, `/puquan-work`, and `/pr` only when installed and relevant to the next task.
