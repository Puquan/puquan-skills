# puquan-skills

Goal: evolve an engineering standard and skill set that prevents code and doc rot and moves AI coding toward reliable automation (human states requirements, agents deliver verified work). Individual workflows will change; these invariants stay.

## Design Taste (when authoring or editing any skill)

- **Structure over prose**: move mechanically enforceable rules into types, lints, scripts, or tests first; treat unstructured agent text as a liability that must earn its context window.
- **AI-friendly code shape**: favor linear control flow over deep nesting, cohesion over micro-splitting, explicit contracts over hidden defaults, self-explaining code over comments, and real-dependency behavior tests (few, high-signal) over heavy mocks.
- **Earned governance**: separate rule legitimacy from enforcement; never invent permanent project policy from generic "best practices", and give every temporary safeguard an exit condition.
- **Empirical over faith**: keep always-on (model-invoked) skills minimal (default specialized workflows to `disable-model-invocation: true`), keep each policy in a single source of truth (`writing-for-agents`), and use blinded ablation when unsure whether extra prompt text helps or hurts.

## Repo Maintenance

- After adding, renaming, moving, or deleting a skill, run `./scripts/check-skills.py` and `./scripts/link-skills.sh --clean`.
- After editing a skill's `description`/triggers or runtime behavior instructions (not typos, phrasing polish, links, or manifests), batch edits and run `eval-skill` at the Light regression tier at most once before committing or opening a PR; reserve Full blinded ablation for explicit `/eval-skill` requests or major rewrites/pruning.
- `.agents/skills/` holds repo-only maintenance skills (`sync-upstreams`, `eval-skill`); they are never published or linked globally.
