---
name: sync-upstreams
description: Check upstream skill repositories for changes and newly added skills since the last sync, evaluate diffs without overwriting local customizations, and port approved improvements.
disable-model-invocation: true
---

# Sync Upstreams

Skills in `puquan-skills` are curated forks and multi-source syntheses, never blind `npx skills update` copies. Use [`upstreams.json`](../../../upstreams.json) and [`scripts/check-upstreams.py`](../../../scripts/check-upstreams.py) at the repository root to inspect upstream movement, discover new upstream skills, and selectively port high-signal changes.

## Steps

1. **Locate repo root and check upstream status.**
   - Resolve `<repo-root>` as the `puquan-skills` workspace root (`../../../` from `.agents/skills/sync-upstreams/`).
   - Run the status scan (optionally filtered to `--skill <name>`):
     ```bash
     python3 "<repo-root>/scripts/check-upstreams.py"
     ```
   - This checks both watched skill paths (`[CHANGED]` / `[unchanged]`) and newly added `SKILL.md` files under each upstream's `skills_roots` (`[NEW SKILL]`).
   - If `[unchanged]` entries exist (upstream repo HEAD moved, watched skill paths untouched), run `--bump <name>` to advance their watermark cleanly. If zero `[CHANGED]` and zero `[NEW SKILL]` entries exist, report `all skills up to date` and stop.
   - *Done when*: every skill with upstream path changes and every newly added upstream skill is identified.

2. **Inspect path-scoped upstream diffs and new skills.**
   - For each `[CHANGED]` skill, fetch its exact commit log, diff, and prior `skipped` decisions:
     ```bash
     python3 "<repo-root>/scripts/check-upstreams.py" --diff <skill-name>
     ```
   - Read [`upstreams.json`](../../../upstreams.json)'s `local_customizations` field alongside the local `SKILL.md` so you know every deliberate local modification to protect.
   - Filter out upstream noise: branding intros (`Initial Response`), newsletter links, links to uninstalled sibling skills, or verbose restatements.
   - For any `[NEW SKILL]` entry, inspect its `SKILL.md` frontmatter and first section to summarize what it does and whether it overlaps an existing local skill.
   - *Done when*: substantive upstream updates and genuinely useful new skills are separated from noise.

3. **Present triage table and pause for approval.**
   - Report one concise table covering every `[CHANGED]` skill:
     | Skill | Upstream change | Verdict (`Port` / `Skip`) | Why & local adaptation note |
     |---|---|---|---|
   - If any `[NEW SKILL]` entries appeared, list them in a short second table (`Upstream | New skill | What it does | Recommend install?`).
   - Stop and wait for the user's call (`port all`, `port <skill>`, `skip <skill>`, or `add <new-skill>`). Never overwrite local files unapproved.
   - *Done when*: the user selects which changes to port, which to skip, and whether to adopt any new upstream skill.

4. **Port approved changes, record skips, and bump watermarks.**
   - Edit each approved skill in `<repo-root>/skills/<bucket>/<skill>/` while strictly preserving:
     - `disable-model-invocation: true` settings and pruned descriptions;
     - multi-source syntheses (e.g. `unslop` positive-rule format + `gate.py`, `emil-design-eng` choreography section, `prototype` hybrid keep + dev guard, `comment-audit` / `test-audit` diff vs. ratchet split);
     - valid relative paths (`../comment-audit/SKILL.md`, `scripts/gate.py`) with zero dangling references.
   - Advance watermarks explicitly:
     - Ported skills: `python3 "<repo-root>/scripts/check-upstreams.py" --bump <skill-name>`
     - Intentionally skipped skills (preserves audit trail of why it was skipped): `python3 "<repo-root>/scripts/check-upstreams.py" --skip <skill-name> --reason "<short reason>"`
     - Reviewed new-skill discoveries: `python3 "<repo-root>/scripts/check-upstreams.py" --bump-discovery --all`
   - If skills were added or renamed, update `upstreams.json`, `README.md`, and the bucket `README.md`, then run `"<repo-root>/scripts/link-skills.sh" --clean`.
   - *Done when*: local edits pass checks, `upstreams.json` watermarks and skip reasons are recorded, and `git diff` in `puquan-skills` is clean and reviewable.
