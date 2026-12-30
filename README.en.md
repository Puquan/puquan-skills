# puquan-skills

[简体中文](./README.md) | **English**

Personal curated collection of 24 AI agent skills focused on the two real bottlenecks in AI software engineering: **(1) aligning human intent & bridging domain knowledge gaps in plain language** before building, and **(2) preventing code and doc rot** through executable repo gates and cross-model adversarial review—so humans can trust the shipped product without reading every line of code or docs. 5 high-frequency skills remain model-invoked; the other 19 specialized workflows set `disable-model-invocation: true`, with always-on budgets mechanically enforced by `scripts/check-skills.py`.

Repository layout and maintenance conventions:

- `skills/<bucket>/<name>/` holds all published skills across [`engineering`](./skills/engineering/README.md) (9), [`frontend`](./skills/frontend/README.md) (11), and [`productivity`](./skills/productivity/README.md) (4), compatible with `npx skills add` and local symlinks.
- `.agents/skills/` holds repo-only maintenance skills (`sync-upstreams`, `eval-skill`); they are never published or symlinked into global skill directories.
- `upstreams.json` tracks upstream repositories, sync watermarks, and local guardrails. After editing skills or metadata, run `./scripts/check-skills.py` to verify frontmatter, context/size budgets, catalog parity, and relative links, and run `./scripts/link-skills.sh --clean` to refresh symlinks and prune broken links.

## Skills catalog (24 total)

### Model-invoked (5 skills)

Active automatically when relevant, with count and total description characters mechanically capped by `check-skills.py`.

| Skill | Bucket | Purpose | Source |
| :--- | :--- | :--- | :--- |
| [correct](./skills/engineering/correct/SKILL.md) | `engineering` | Turn evidenced repeated mistakes into maintainable safeguards, separating rule legitimacy from mechanical enforcement | [pstack/correct](https://github.com/cursor/plugins/tree/main/pstack/skills/correct) |
| [emil-design-eng](./skills/frontend/emil-design-eng/SKILL.md) | `frontend` | UI craft, micro-interactions, easing/timing decisions, and multi-element choreography (with core `choreograph` rules folded in) | [emilkowalski/skills](https://github.com/emilkowalski/skills) (`emil-design-eng` + `choreograph`) |
| [modern-web-guidance](./skills/frontend/modern-web-guidance/SKILL.md) | `frontend` | Query current HTML, CSS, and Web API best practices before writing frontend code | [googlechrome/modern-web-guidance](https://github.com/googlechrome/modern-web-guidance) |
| [plain-decision](./skills/productivity/plain-decision/SKILL.md) | `productivity` | Translate jargon-heavy technical or product choices into plain language and concrete consequences before deciding | Original |
| [writing-for-agents](./skills/productivity/writing-for-agents/SKILL.md) | `productivity` | Modern 2026 authoring & pruning guide for `SKILL.md`, `AGENTS.md`, and `CLAUDE.md` (structure/scripts first, degrees of freedom, progressive disclosure, empirical pruning) | Local evolution (2026 primary sources) |

### User-invoked (19 skills)

All set `disable-model-invocation: true`, staying out of the default system prompt until invoked explicitly.

| Command | Bucket | Purpose | Source |
| :--- | :--- | :--- | :--- |
| `/review` ([SKILL.md](./skills/engineering/review/SKILL.md)) | `engineering` | Cross-model adversarial review and bounded `Review → Triage → Fix → Re-Review` convergence loop for code diffs, PRDs, architecture designs, or skills; probes native multi-provider subagents and Herdr (`hc`) CLIs with optional `~/.agents/review-defaults.md` | Original (Herdr bridge adapted from [ninehills/skills](https://github.com/ninehills/skills)) |
| `/comment-audit` ([SKILL.md](./skills/engineering/comment-audit/SKILL.md)) | `engineering` | Diagnose comment rot, guilty suppressions, and clustered architectural excuses (report-first, optional approved cleanup, no standing gates) | [pstack/no-comments](https://github.com/cursor/plugins/tree/main/pstack/skills/no-comments) |
| `/test-audit` ([SKILL.md](./skills/engineering/test-audit/SKILL.md)) | `engineering` | Diagnose test harness flaws, pyramid inversion, and low-signal tests via the two-edit behavior bar (report-first, optional approved cleanup) | [pstack/principle-test-behavior-not-implementation](https://github.com/cursor/plugins/tree/main/pstack/skills/principle-test-behavior-not-implementation), [pstack/tdd](https://github.com/cursor/plugins/tree/main/pstack/skills/tdd) |
| `/no-prose` ([SKILL.md](./skills/engineering/no-prose/SKILL.md)) | `engineering` | Audit agent-facing prose and ADR docs, move enforceable rules into checks, protect low-frequency runbooks and external sources, and prune surviving text by blinded ablation | [pstack/no-prose](https://github.com/cursor/plugins/tree/main/pstack/skills/no-prose) |
| `/write-adr` ([SKILL.md](./skills/engineering/write-adr/SKILL.md)) | `engineering` | Record, replace, or retire a high-bar ADR for an irreducible, hard-to-reverse architectural tradeoff that code, types, and tests cannot express | Original |
| `/setup-repo` ([SKILL.md](./skills/engineering/setup-repo/SKILL.md)) | `engineering` | Set up new or existing repos on the minimal capability baseline: executable quality checks, CI parity, tracker CLI checks, and a lean root `AGENTS.md` with zero default prose scaffolds | Diverged local |
| `/rebuild-repo` ([SKILL.md](./skills/engineering/rebuild-repo/SKILL.md)) | `engineering` | Audit an existing repo's engineering foundations (test isolation, environment parity, CI permissions, bloated custom scripts), agent prose, and ADRs, then run a subtraction-first rebuild | Original (orchestrates `setup-repo`, `correct`, `no-prose`, `write-adr`, `test-audit`, `comment-audit`) |
| `/report-skill-issue` ([SKILL.md](./skills/engineering/report-skill-issue/SKILL.md)) | `engineering` | Collect real-world `puquan-skills` defects or friction from any host project, diagnose structural/deletion/script fixes first, sanitize, and submit to `Puquan/puquan-skills` after approval | Original |
| `/ui-polish` ([SKILL.md](./skills/frontend/ui-polish/SKILL.md)) | `frontend` | Unified frontend polish router covering component vs page scope, read-only audit, UI unslop, keyboard, skeletons, first-load bundle/fonts, and a `compare.html` generator | Original (routes to sibling frontend skills) |
| `/prototype` ([SKILL.md](./skills/frontend/prototype/SKILL.md)) | `frontend` | Build 3-5 working UI variants on an isolated dev-only route behind a live floating picker with hybrid promotion | [emilkowalski/prototype](https://github.com/emilkowalski/skills/tree/main/skills/prototype) |
| `/pick-ui-library` ([SKILL.md](./skills/frontend/pick-ui-library/SKILL.md)) | `frontend` | Pick proven frontend libraries (Base UI, Sonner, cmdk, Motion, Virtuoso) over hand-rolled primitives | [emilkowalski/pick-ui-library](https://github.com/emilkowalski/skills/tree/main/skills/pick-ui-library) |
| `/break-ui` ([SKILL.md](./skills/frontend/break-ui/SKILL.md)) | `frontend` | Stress-test UI components with realistic worst-case data (long names/emails, RTL, emoji, 1,000-row lists) behind a dev toggle and report layout breaks | [emilkowalski/break-ui](https://github.com/emilkowalski/skills/tree/main/skills/break-ui) |
| `/fix-layout-shift` ([SKILL.md](./skills/frontend/fix-layout-shift/SKILL.md)) | `frontend` | Locate and fix load-time and post-interaction layout shifts (CLS) on Slow 4G with before/after measurements | [emilkowalski/fix-layout-shift](https://github.com/emilkowalski/skills/tree/main/skills/fix-layout-shift) |
| `/mobile-native` ([SKILL.md](./skills/frontend/mobile-native/SKILL.md)) | `frontend` | Audit and fix mobile web tells including sticky hover, tap highlight, `100dvh`, input zoom, and safe areas | [emilkowalski/mobile-native](https://github.com/emilkowalski/skills/tree/main/skills/mobile-native) |
| `/review-animations` ([SKILL.md](./skills/frontend/review-animations/SKILL.md)) | `frontend` | Review animation and motion code for easing, duration, transform origin, interruptibility, GPU compositing, and reduced motion | [emilkowalski/review-animations](https://github.com/emilkowalski/skills/tree/main/skills/review-animations) |
| `/interrupt-ui` ([SKILL.md](./skills/frontend/interrupt-ui/SKILL.md)) | `frontend` | Interrupt animations at 30%/70% or via rapid toggles and fix jumps, restarts, and blocked clicks | [emilkowalski/interrupt-ui](https://github.com/emilkowalski/skills/tree/main/skills/interrupt-ui) |
| `/learn-taste` ([SKILL.md](./skills/frontend/learn-taste/SKILL.md)) | `frontend` | Route a session's visual and interaction corrections to the narrowest durable layer: primitives, lint checks, local `AGENTS.md`, or project design skills | [emilkowalski/learn-taste](https://github.com/emilkowalski/skills/tree/main/skills/learn-taste) |
| `/shape` ([SKILL.md](./skills/productivity/shape/SKILL.md)) | `productivity` | Clarify messy ideas, unfamiliar domains, or pasted references in plain language via interactive `ask_user`, verbatim contract grounding, and dated primary-source checks before building or persisting a durable doc | Original |
| `/unslop` ([SKILL.md](./skills/productivity/unslop/SKILL.md)) | `productivity` | Strip AI tells and typography defects from Chinese/English docs, release copy, technical specs, and PPTX decks with the bundled `gate.py` checker | [pstack/unslop](https://github.com/cursor/plugins/tree/main/pstack/skills/unslop), [tw93/Waza `write`](https://github.com/tw93/Waza/tree/main/skills/write) |

## Installation

### 1. Install via `skills` CLI

Install all skills or pick individual ones for Claude Code, Cursor, OpenAI Codex, Google Antigravity, Windsurf, or OpenCode:

```bash
# Interactive picker or full install
npx skills@latest add Puquan/puquan-skills

# Install a single skill (e.g. shape, review, or unslop)
npx skills@latest add Puquan/puquan-skills --skill review
```

### 2. Local symlink workflow

For ongoing maintenance or local edits, clone the repo and run the symlink script. By default it symlinks every published skill into `~/.agents/skills`, `~/.claude/skills`, and `~/.gemini/config/skills` (covering Pi, Codex, Cursor, OpenCode, Claude Code, and Google Antigravity) so edits or `git pull` take effect immediately:

```bash
git clone https://github.com/Puquan/puquan-skills.git
cd puquan-skills
./scripts/link-skills.sh --clean
```

`--clean` also removes broken symlinks left by retired skills or external paths. Pass `--dest <dir>` (repeatable) to target custom directories.

## Invocation

- Claude Code / Cursor / Google Antigravity / VS Code Copilot: `/skill-name` (e.g. `/shape`, `/review`, `/ui-polish`)
- Pi: `/skill:skill-name`
- OpenAI Codex: `$skill-name`

## Maintenance & upstream sync

Never run `npx skills update` against `~/.agents/skills`. Blind overwrites wipe local `disable-model-invocation` settings, description pruning, and multi-source syntheses.

Inside this repository, run the repo-local `/sync-upstreams` skill (in `.agents/skills/sync-upstreams/`) or invoke the maintenance scripts directly:

```bash
# 1. Scan upstream repositories for watched-path changes and new skills
python3 scripts/check-upstreams.py

# 2. Inspect exact upstream git log and diff for one skill
python3 scripts/check-upstreams.py --diff prototype

# 3. Advance the synced SHA after porting, or record a skip reason
python3 scripts/check-upstreams.py --bump prototype
python3 scripts/check-upstreams.py --skip prototype --reason "Branding-only upstream edit"

# 4. Validate skill metadata, budget guardrails, bilingual README parity, and script tests
python3 scripts/check-skills.py
python3 -m unittest discover -s scripts -p 'test_*.py'
```

## Upstream credits & license

Skills in this repository build on or synthesize work from these open-source projects:

- **[Emil Kowalski: `emilkowalski/skills`](https://github.com/emilkowalski/skills)** (MIT): design engineering craft, animation physics, `prototype` picker, `break-ui`, `fix-layout-shift`, `mobile-native`, and `pick-ui-library`.
- **[Lauren Tan (`@poteto`) & Cursor: `cursor/plugins` (`pstack`)](https://github.com/cursor/plugins/tree/main/pstack)** (MIT): `unslop` rule density, `no-comments`, `no-prose` ablation audit, `correct` safeguard loop, adversarial verification, and behavior-testing bar.
- **[Tw93: `tw93/Waza`](https://github.com/tw93/Waza)** (MIT): Chinese/English editorial stance (`Voice > Rules`, `Material Gate`) and deterministic CJK/Latin punctuation checking.
- **[Google Chrome: `modern-web-guidance`](https://github.com/googlechrome/modern-web-guidance)** (Apache-2.0): modern HTML, CSS, and Web API best practices.
- **[Ninehills: `ninehills/skills`](https://github.com/ninehills/skills)** (MIT): Herdr (`hc`) persistent interactive terminal multi-CLI orchestration and drift-control patterns.

License: [MIT](./LICENSE)
