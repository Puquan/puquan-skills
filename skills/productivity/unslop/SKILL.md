---
name: unslop
description: Cut AI tells and polish Chinese or English non-code copy while preserving voice and facts.
disable-model-invocation: true
---

# Unslop

Cut AI tells from non-code prose and copy while keeping the speaker's voice, facts, and structure intact.

## Steps

1. **Lock target and baseline.**
   - Locate the text in pasted input or repository files before asking. Lock audience, language (from the text, or prompt when drafting), and surface. Ask only when audience ambiguity changes register.
   - **Drafting from scratch (Material Gate)**: inventory concrete material first (lived actions, numbers, quotes, artifacts). Each section requires a distinct, non-obvious material; ask up to 3 focused questions or shorten the plan rather than padding with consensus filler. Read 1-2 existing pieces by the author when matching their voice.
   - **Author's finished draft**: restrict edits to broken phrasing, typos, and unmistakable AI tells, and return a per-sentence change list so the author can veto any edit.
   - *Done when*: source text, audience, language, and edit scope are fixed.

2. **Load only matching references.**
   - Chinese or mixed CJK/Latin copy -> read [`references/rules-zh.md`](references/rules-zh.md).
   - English copy -> read [`references/rules-en.md`](references/rules-en.md).
   - Bilingual pair -> read both language files and align claims, item counts, and native register across both versions.
   - Specialized surface -> read only the matching section of [`references/surfaces.md`](references/surfaces.md):
     - Slide deck / PPTX / keynote / poster copy -> `## Slides & PPTX`
     - Installation steps, UI instructions, error messages, specs -> `## Technical Instructions`
     - Changelog, release notes, launch post, social thread -> `## Release & Social Copy`
     - Multi-section article needing structural deduplication -> `## Long-form Structure`
   - *Done when*: the exact language ruleset and any matching surface section are in context.

3. **Subtract and rewrite.**
   - Scan against every loaded rule; match the **smell** (rhetorical posture, template rhythm, translationese), never mechanical string replacement. When one flagged phrase appears, sweep the whole piece for the same smell class.
   - **Voice > Rules**: preserve the author's colloquialisms, convictions, emotional intensity, deliberate series titles, and verbatim quotes. Leave natural, stable sentences untouched.
   - **Subtract first**: cut throat-clearing openers, meta-commentary, restated conclusions, and stock transitions before rewording clauses. Edit in place; preserve headings, links, frontmatter, and media unless restructuring was requested.
   - *Done when*: every AI smell is resolved without inventing facts, flattening voice, or altering meaning.

4. **Gate and diff audit.**
   - Run [`scripts/gate.py`](scripts/gate.py) (resolved relative to this `SKILL.md` directory) on the produced prose, skipping only when the surface explicitly preserves special typography:
     ```bash
     python3 "<skill-dir>/scripts/gate.py" --lang <zh|en|ja|auto> <file>
     ```
     (Or pipe pasted text via `stdin`; `--fix` repairs unambiguous zh spacing/punctuation and en curly quotes.)
   - Re-read the full diff from top to bottom: verify every fix kept its subject, conditions, numbers, and slot width, and introduced zero new clichés.
   - *Done when*: `gate.py` exits `0` (`gate: ok`) and the diff preserves every factual claim and structural asset.

## Output

- **Pasted text**: output the polished copy directly (append the per-sentence change list only for an author's finished draft).
- **Repository files**: apply edits in place and report the scoped diff plus gate status.
