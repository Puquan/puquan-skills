# puquan-skills

Goal: close the two real bottlenecks in AI software engineering—(1) **aligning human intent & bridging domain knowledge gaps** in plain language before building, and (2) **preventing code and doc rot** through executable repo gates and independent cross-model adversarial verification—so humans can trust the shipped product without reading every line of code or docs.

## Design Taste (when authoring or editing any skill)

- **Structure over prose**: move mechanically enforceable rules into types, lints, scripts, or tests first; treat unstructured agent text as a liability that must earn its context window. Never write heavy workflow manuals teaching frontier models basic coding, branching, or TDD choreography.
- **Empirical & dated-source discipline**: never bluff best practices from stale priors or sycophantically echo guesses. Verify current docs/studies/code first and cite concrete sources with dates (or label an inference plainly); use blinded ablation when unsure whether extra prompt text helps or hurts.
- **Earned governance & net-subtraction**: separate rule legitimacy from enforcement, give every temporary safeguard an exit condition, and keep each policy in one source of truth (`writing-for-agents`). When fixing a skill issue, prefer deleting bad mechanisms, moving checks into scripts, or tightening cross-model verification over appending defensive prose—never grow a skill by patch-on-patch sediment.
- **Bounded context budgets**: keep always-on (`model-invoked`) skills strictly capped (enforced by `scripts/check-skills.py`), default specialized workflows to `disable-model-invocation: true`, and push conditional references behind explicit load triggers.

## Repo Maintenance

- After adding, renaming, moving, or deleting a skill, run `./scripts/check-skills.py` and `./scripts/link-skills.sh --clean`.
- After editing a skill's `description`/triggers or runtime behavior instructions (not typos, phrasing polish, links, or manifests), batch edits and run `eval-skill` at the Light regression tier at most once before committing or opening a PR; reserve Full blinded ablation for explicit `/eval-skill` requests or major rewrites/pruning.
- `.agents/skills/` holds repo-only maintenance skills (`sync-upstreams`, `eval-skill`); they are never published or linked globally.
