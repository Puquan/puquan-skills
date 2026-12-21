# puquan-skills

Personal curated collection of AI agent skills for software engineering, UI craft, and clear prose. Built to prevent code and doc rot while pushing AI coding toward reliable automation—with strict **context-budget discipline** (9 high-leverage skills model-invoked in always-on context; 22 specialized workflows user-invoked via `disable-model-invocation: true` at zero idle token cost).

## Philosophy

- **Anti-rot by default**: continuously prune dead comments, brittle tests, and stale prose rather than only accumulating rules.
- **Structure over prose**: push mechanically enforceable rules into types, lints, scripts, and real-dependency behavior tests instead of growing prompt text.
- **Context budget & empirical iteration**: keep always-on context tiny, keep each policy in one place, and prefer evidence (blinded ablation / real runs) over intuition when evolving skills.

## Repository Layout

```text
puquan-skills/
├── skills/
│   ├── engineering/     # Architecture, planning, red-team, issue execution, reviews, hygiene (16)
│   ├── frontend/        # UI craft, polish router, motion, prototyping, stress-testing, CLS, mobile web (11)
│   └── productivity/    # Idea shaping, prose unslopping, decision framing, agent-doc craft (4)
├── .agents/skills/
│   ├── eval-skill/      # Repo-local skill for change-scaled blinded skill evals & ablations
│   └── sync-upstreams/  # Repo-local skill (/sync-upstreams) for maintaining upstream forks
├── scripts/
│   ├── check-skills.py      # Validates skill frontmatter, manifest/README parity, and relative links
│   ├── check-upstreams.py   # Tracks upstream git commits/diffs per skill without overwriting local edits
│   ├── link-skills.sh       # Symlinks every skill into ~/.agents/skills and ~/.claude/skills
│   └── test_scripts.py      # Behavior tests for repo maintenance and gate scripts
├── upstreams.json       # Source-of-truth lineage manifest (upstream repos, paths, synced SHAs, local guardrails)
└── LICENSE              # MIT (with full upstream attributions)
```

## Installation

### Option 1: Install via `skills` CLI (recommended for sharing)

Install the full collection or pick individual skills into any supported coding agent (Claude Code, Cursor, Codex, Antigravity, Windsurf, OpenCode):

```bash
# Interactive picker or full install
npx skills@latest add Puquan/puquan-skills

# Install a single skill (e.g. unslop or prototype)
npx skills@latest add Puquan/puquan-skills --skill unslop
```

### Option 2: Local symlink workflow (for maintaining this repo)

Clone the repository and symlink every skill into `~/.agents/skills` and `~/.claude/skills` so local edits or `git pull` take effect immediately:

```bash
git clone https://github.com/Puquan/puquan-skills.git
cd puquan-skills
./scripts/link-skills.sh --clean
```

(`--clean` prunes broken symlinks left behind by retired skills.)

---

## Skills Catalog (31 Total)

### Model-invoked (9 skills: active automatically when relevant)

| Skill | Bucket | Purpose | Upstream Lineage |
| :--- | :--- | :--- | :--- |
| **[code-review](./skills/engineering/code-review/SKILL.md)** | `engineering` | Parallel two-axis diff review (Standards + Spec, including WIP) with Scope Hygiene circuit-breaker, active slice scoping, seam/lifecycle checks, and on-demand rot gates | Fork of [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/engineering/code-review) + [ce-code-review](https://github.com/EveryInc/compound-engineering-plugin/tree/main/skills/ce-code-review) |
| **[codebase-design](./skills/engineering/codebase-design/SKILL.md)** | `engineering` | Deep-module vocabulary for interface boundaries, seams, and AI navigability | [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/engineering/codebase-design) |
| **[correct](./skills/engineering/correct/SKILL.md)** | `engineering` | Turn evidenced repeated mistakes into maintainable safeguards, with separate policy approval and enforcement paths | [pstack/correct](https://github.com/cursor/plugins/tree/main/pstack/skills/correct) |
| **[diagnosing-bugs](./skills/engineering/diagnosing-bugs/SKILL.md)** | `engineering` | Tight reproduction and hypothesis-elimination loop for hard bugs and regressions | [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/engineering/diagnosing-bugs) |
| **[pr](./skills/engineering/pr/SKILL.md)** | `engineering` | Write clear, structured Pull Request descriptions | [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/engineering/pr) |
| **[emil-design-eng](./skills/frontend/emil-design-eng/SKILL.md)** | `frontend` | UI polish, micro-interactions, easing/timing decisions, and multi-element choreography | Synthesis of [emilkowalski/skills](https://github.com/emilkowalski/skills) (`emil-design-eng` + `choreograph`) |
| **[modern-web-guidance](./skills/frontend/modern-web-guidance/SKILL.md)** | `frontend` | Query up-to-date HTML, CSS, and Web API best practices before building web UI | [googlechrome/modern-web-guidance](https://github.com/googlechrome/modern-web-guidance) |
| **[plain-decision](./skills/productivity/plain-decision/SKILL.md)** | `productivity` | Ground jargon-heavy choices and abstract tradeoffs in plain language and concrete consequences | Original |
| **[writing-for-agents](./skills/productivity/writing-for-agents/SKILL.md)** | `productivity` | Principles for writing predictable `SKILL.md`, `AGENTS.md`, and `CLAUDE.md` files | [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/productivity/writing-for-agents) |

### User-invoked (22 skills: `disable-model-invocation: true`, zero idle context load)

| Command | Bucket | Purpose | Upstream Lineage |
| :--- | :--- | :--- | :--- |
| **`/comment-audit`** ([SKILL.md](./skills/engineering/comment-audit/SKILL.md)) | `engineering` | Diagnose comment rot, guilty suppressions, and clustered architectural excuses (report-first, optional approved cleanup, no standing gates) | Synthesis of [Matt Pocock's prompt](https://x.com/mattpocockuk/status/2123798388227403983) + [pstack/no-comments](https://github.com/cursor/plugins/tree/main/pstack/skills/no-comments) (standalone, harness-agnostic) |
| **`/test-audit`** ([SKILL.md](./skills/engineering/test-audit/SKILL.md)) | `engineering` | Diagnose test harness flaws, pyramid inversion, and low-signal tests via the two-edit behavior bar (report-first, optional approved cleanup) | Synthesis of [pstack/principle-test-behavior-not-implementation](https://github.com/cursor/plugins/tree/main/pstack/skills/principle-test-behavior-not-implementation) + [pstack/tdd](https://github.com/cursor/plugins/tree/main/pstack/skills/tdd) |
| **`/no-prose`** ([SKILL.md](./skills/engineering/no-prose/SKILL.md)) | `engineering` | Audit agent-facing prose & ADR docs, replace enforceable rules with checks, protect low-frequency runbooks/external sources, verify post-deletion reachability, and prune surviving text by blinded ablation | Fork of [pstack/no-prose](https://github.com/cursor/plugins/tree/main/pstack/skills/no-prose) (standalone, harness-agnostic) |
| **`/write-adr`** ([SKILL.md](./skills/engineering/write-adr/SKILL.md)) | `engineering` | Record, replace, or retire a high-bar ADR for an irreducible, hard-to-reverse architectural tradeoff that code, types, lints, and tests cannot express | Original (replaces `domain-modeling`) |
| **`/puquan-plan`** ([SKILL.md](./skills/engineering/puquan-plan/SKILL.md)) | `engineering` | Right-sized planning: chat brief, two-shape architecture sketch, or temporary `docs/plans/*.md` scaffolding with Goal Capsule, PR groups, seam contracts, and hard gates (Fast-Path from `/shape`) | Synthesis of [ce-plan](https://github.com/EveryInc/compound-engineering-plugin/tree/main/skills/ce-plan), [pstack/architect](https://github.com/cursor/plugins/tree/main/pstack/skills/architect), `to-spec` |
| **`/to-tickets`** ([SKILL.md](./skills/engineering/to-tickets/SKILL.md)) | `engineering` | Split ready PR groups from a plan into cold-start self-sufficient issues with anchors, seam contracts, proof bars, and `Blocked by` edges for team or worktree/Herdr execution | Fork of [mattpocock/to-tickets](https://github.com/mattpocock/skills/tree/main/skills/engineering/to-tickets) |
| **`/puquan-work`** ([SKILL.md](./skills/engineering/puquan-work/SKILL.md)) | `engineering` | Execute issues (`#133 #144`), `docs/plans/*.md`, or briefs—locking Inline / Parallel / Herdr worktree mode once at kickoff, then running autonomously with Hard Stop Gates, Cross-Seam checks, `code-review`, and plan retirement | Synthesis of [mattpocock/implement-spec](https://github.com/mattpocock/skills/tree/main/skills/engineering/implement-spec), `implement`, [ce-work](https://github.com/EveryInc/compound-engineering-plugin/tree/main/skills/ce-work), `tdd` |
| **`/interrogate`** ([SKILL.md](./skills/engineering/interrogate/SKILL.md)) | `engineering` | Parallel red-team stress-test for code changes, plans, and large designs (proof-only findings, adaptive cross-model panel) | Synthesis of [pstack/interrogate](https://github.com/cursor/plugins/tree/main/pstack/skills/interrogate), `arena`, `in-your-own-words` |
| **`/setup-repo`** ([SKILL.md](./skills/engineering/setup-repo/SKILL.md)) | `engineering` | Set up new/existing repos on the minimal capability baseline: executable quality gates, CI parity, tracker prerequisites, and lean root `AGENTS.md` (zero default prose scaffolds) | [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/engineering/setup-matt-pocock-skills) |
| **`/rebuild-repo`** ([SKILL.md](./skills/engineering/rebuild-repo/SKILL.md)) | `engineering` | Audit a repo's foundations (test harness, environment parity, CI control plane, bloated custom gates), agent prose, and ADRs, then run a subtraction-first rebuild converging on the minimal capability baseline | Original (orchestrates `setup-repo`, `correct`, `no-prose`, `write-adr`, `codebase-design`, `test-audit`, `comment-audit`) |
| **`/report-skill-issue`** ([SKILL.md](./skills/engineering/report-skill-issue/SKILL.md)) | `engineering` | Report a real-world `puquan-skills` defect or friction from any project as a sanitized, principles-aligned issue to `Puquan/puquan-skills` | Original |
| **`/ui-polish`** ([SKILL.md](./skills/frontend/ui-polish/SKILL.md)) | `frontend` | Unified frontend polish router (component vs page scope, read-only full audit, UI unslop, keyboard, skeletons, bundle/fonts, plus `compare.html` generator) | Original (routes to `break-ui`, `fix-layout-shift`, `mobile-native`, `review-animations`, `interrupt-ui`, `emil-design-eng`, and `learn-taste`) |
| **`/prototype`** ([SKILL.md](./skills/frontend/prototype/SKILL.md)) | `frontend` | Build 3-5 working UI variants on an isolated dev-guarded route behind a live glass picker | Synthesis of [emilkowalski/prototype](https://github.com/emilkowalski/skills/tree/main/skills/prototype) + [mattpocock/prototype](https://github.com/mattpocock/skills/tree/main/skills/engineering/prototype) |
| **`/pick-ui-library`** ([SKILL.md](./skills/frontend/pick-ui-library/SKILL.md)) | `frontend` | Pick battle-tested frontend libraries (Base UI, Sonner, cmdk, Motion, Virtuoso) | Fork of [emilkowalski/pick-ui-library](https://github.com/emilkowalski/skills/tree/main/skills/pick-ui-library) |
| **`/break-ui`** ([SKILL.md](./skills/frontend/break-ui/SKILL.md)) | `frontend` | Feed UI components realistic worst-case data behind a dev toggle and report layout breaks | Fork of [emilkowalski/break-ui](https://github.com/emilkowalski/skills/tree/main/skills/break-ui) |
| **`/fix-layout-shift`** ([SKILL.md](./skills/frontend/fix-layout-shift/SKILL.md)) | `frontend` | Find and fix load-time and post-interaction layout shifts (CLS) on Slow 4G with before/after video proof | Fork of [emilkowalski/fix-layout-shift](https://github.com/emilkowalski/skills/tree/main/skills/fix-layout-shift) |
| **`/mobile-native`** ([SKILL.md](./skills/frontend/mobile-native/SKILL.md)) | `frontend` | Fix mobile web tells (sticky hover, tap highlight, `100dvh`, input zoom, safe areas) | Fork of [emilkowalski/mobile-native](https://github.com/emilkowalski/skills/tree/main/skills/mobile-native) |
| **`/review-animations`** ([SKILL.md](./skills/frontend/review-animations/SKILL.md)) | `frontend` | Review animation and motion code against strict craft standards (easing, duration, origin, interruptibility, GPU, reduced motion) | Fork of [emilkowalski/review-animations](https://github.com/emilkowalski/skills/tree/main/skills/review-animations) |
| **`/interrupt-ui`** ([SKILL.md](./skills/frontend/interrupt-ui/SKILL.md)) | `frontend` | Interrupt animations halfway (30%/70%, rapid toggles, mid-close clicks) and fix jumps, restarts, or blocked clicks | Fork of [emilkowalski/interrupt-ui](https://github.com/emilkowalski/skills/tree/main/skills/interrupt-ui) |
| **`/learn-taste`** ([SKILL.md](./skills/frontend/learn-taste/SKILL.md)) | `frontend` | Route a session's design corrections to the narrowest durable layer (primitives, lint checks, local `AGENTS.md`, or judgment-only `DESIGN.md` / project skills) | Fork of [emilkowalski/learn-taste](https://github.com/emilkowalski/skills/tree/main/skills/learn-taste) |
| **`/shape`** ([SKILL.md](./skills/productivity/shape/SKILL.md)) | `productivity` | Explore a rough idea or clarify an ambiguous requirement in plain language into a grounded Requirements Contract ready for `/puquan-plan` or `/puquan-work` | Synthesis of [ce-brainstorm](https://github.com/EveryInc/compound-engineering-plugin/tree/main/skills/ce-brainstorm), [ninehills/requirement-polish-zh](https://github.com/ninehills/skills/tree/main/.plugins/requirement-polish-zh/skills/requirement-polish-zh), and `pstack` (`in-your-own-words`, `reframe`, `sharpen`) |
| **`/unslop`** ([SKILL.md](./skills/productivity/unslop/SKILL.md)) | `productivity` | Strip AI tells from Chinese/English prose, docs, release/social copy & PPTX + `gate.py` | Synthesis of [pstack/unslop](https://github.com/cursor/plugins/tree/main/pstack/skills/unslop) + [tw93/Waza `write`](https://github.com/tw93/Waza/tree/main/skills/write) |

---

## Tracking & Updating Upstreams

Never run `npx skills update` against `~/.agents/skills`: blind overwrites wipe local `disable-model-invocation` settings, context-load pruning, and multi-source syntheses.

When working inside this repository, run the project-local `/sync-upstreams` skill (located in `.agents/skills/sync-upstreams/`, excluded from global installs), or invoke the tracker script directly:

```bash
# 1. Check which upstream skill paths changed and whether upstreams added new skills
python3 scripts/check-upstreams.py

# 2. Inspect exact upstream git log + diff for one skill
python3 scripts/check-upstreams.py --diff prototype

# 3. Advance the synced SHA after porting, or record a skip reason
python3 scripts/check-upstreams.py --bump prototype
python3 scripts/check-upstreams.py --skip prototype --reason "Branding-only upstream edit"
```

## Upstream Credits & Inspiration

Grateful to the open-source authors whose work grounds this collection:
- **[Matt Pocock: `mattpocock/skills`](https://github.com/mattpocock/skills)** (MIT): `writing-for-agents`, deep-module engineering workflows, spec/review pipelines, and symlinked bucket organization.
- **[Emil Kowalski: `emilkowalski/skills`](https://github.com/emilkowalski/skills)** (MIT): design engineering craft, animation physics, `prototype` picker, `break-ui`, `fix-layout-shift`, `mobile-native`, and `pick-ui-library`.
- **[Lauren Tan (`@poteto`) & Cursor: `cursor/plugins` (`pstack`)](https://github.com/cursor/plugins/tree/main/pstack)** (MIT): `unslop` stable-rule density, `no-comments` review rules, `no-prose` doc-rot audit & ablation, `interrogate`, `architect`, `correct` safeguard loop, `in-your-own-words`/`reframe`/`sharpen` foundations for `shape`, and `principle-test-behavior-not-implementation`.
- **[Tw93: `tw93/Waza`](https://github.com/tw93/Waza)** (MIT): Chinese/English editorial stance (`Voice > Rules`, `Material Gate`) and deterministic CJK/Latin punctuation checking.
- **[Google Chrome: `modern-web-guidance`](https://github.com/googlechrome/modern-web-guidance)** (Apache-2.0): modern HTML, CSS, and Web API best practices.
- **[EveryInc: `compound-engineering-plugin`](https://github.com/EveryInc/compound-engineering-plugin)** (MIT): settled-decision provenance, unified plan contracts & PR groups (`ce-plan`, `ce-brainstorm`), inline-first execution & parallel safety checks (`ce-work`), and slice-scoped review (`ce-code-review`).
- **[Ninehills: `ninehills/skills`](https://github.com/ninehills/skills)** (MIT): restate-first alignment, 3-way question triage, 4 anti-drift anchors (`requirement-polish-zh`), and Herdr (`hc`) persistent worktree terminal patterns.

## License

[MIT](./LICENSE)
