# Surface Rules (Load Only Matching Section)

Read only the section matching the current task surface. Base language rules (`rules-zh.md` or `rules-en.md`) still apply unless a surface rule explicitly overrides them.

## Internal Technical & Architecture Docs

Apply to internal architecture docs, RFCs/design docs, technical proposals, and meeting/review notes. Optimize for fast review and accurate decisions, not editorial flair:

- **Factual, scannable headings (overrides editorial/assertion headline defaults)**: use plain, concrete scope headings (`总体架构与系统边界`, `四档交付版本与节点拆分`, `Data ownership`, `Migration sequence`) so reviewers locate decisions quickly. Keep headings free of persuasion framing, contrast templates (`为什么 X，而不是 Y`), hype (`告别`, `止血`, `颠覆`), or slogan tails (`不搞一刀切`, `绝不双写`).
- **Constraints and trade-offs up front**: lead each section with the concrete boundary, ownership rule, failure mode, or trade-off. Cut rallying cries, vows, and dramatic urgency.
- **Diagrams and tables carry inventory; prose carries rationale**: when a Mermaid diagram or table lists components, dependencies, or tiers, do not restate the same component list in adjacent prose; write only the constraints, invariants, and trade-offs the visual cannot show.
- **Cross-file consistency**: across a multi-file doc set, verify system names, tier counts, ownership boundaries, and rollout phases match across files, and cut sections that only summarize another file in the set.

## Slides & PPTX

Deck copy fails when slides read like pasted essays or corporate slogans. Optimize for rapid visual scanning while the speaker talks:

- **Assertion headlines**: write each slide title as a short, concrete takeaway (`Cache cuts p99 latency by 60%` / `缓存把 p99 延迟压低 60%`), never a bare topic noun (`Caching Overview` / `缓存概述`).
- **One idea per slide, scannable fragments**: unlike article prose, slide bullets SHOULD be tight parallel fragments (typically <= 3-5 items per slide, <= 12 English words or <= 20 Chinese characters per line). Move full explanatory sentences and transitions into **Speaker Notes**, where conversational human prose applies.
- **Data & labels over prose**: turn comparisons, timelines, and multi-attribute lists into compact table cells, metric callouts (`150k -> 2k tokens`), or flow steps rather than paragraph blocks.
- **Zero slot overflow**: respect card and column width budgets; keep parallel cards matched in grammatical shape and approximate character length so layouts stay balanced.

## Technical Instructions

Apply to setup steps, runbooks, UI walkthroughs, CLI/API docs, and error messages. Target **one recoverable meaning**, never stylistic flair:

- **Explicit actor and object**: name which component or user performs each action (`After the worker notifies the scheduler, the worker retries`). Keep passive voice only when the actor truly does not matter; never invent a subject that turns user responsibility into a false system guarantee.
- **Exact UI and code literals**: preserve exact menu labels, flags, paths, and state names (`cancel` vs `timeout` vs `fail`). Match the real on-screen string rather than a friendlier synonym the user cannot find.
- **Attached conditions and sequence**: keep `only if` (necessary) distinct from `if` (sufficient), `and` distinct from `or`, and prerequisites attached to the step they guard (`After the upload completes, delete the local copy`). Number steps only when order matters.
- **Preserved obligation and certainty**: keep `must`, `should`, `can`, and `may` exact. In error text, separate observed failure from suspected cause and verified remedy; never invent troubleshooting steps or root causes not grounded in the source.

## Release & Social Copy

Apply to changelogs, release notes, launch announcements, and X/Twitter or community posts:

- **Artifact-grounded claims**: verify every feature, metric, and fix against real commits, diffs, screenshots, or runnable behavior. Match the target repository's prior release format and length when available.
- **User-visible outcomes**: frame release notes around what changed for the user (`App Store updates now run inside the app`) rather than internal plumbing (`Add CKDownloadQueue observer`), grouped by user-perceivable surface rather than vague buckets like `Misc polish` / `细节打磨`.
- **Release note vs. social post**: release notes cover every distinct user-visible outcome in one crisp sentence per item; social launch posts pick **2-4 highlights**, lead with context or community credit, include one genuine maker stance, and close with a casual invitation (`欢迎试试`) rather than hard-sell CTAs (`立即升级！`).
- **Fold & slot budget**: size social copy to platform fold limits before writing, and verify character counts on single-line titles or badges.

## Long-form Structure

Apply when editing or reviewing multi-section essays, white papers, or multi-file doc sets needing structural deduplication:

- **Map before line-editing**: scan all headings, tables, and callouts first to catch cross-section repetition (the same checklist or takeaway stated in three sections) and table re-reading (prose repeating the table above it). Keep the single strongest occurrence and cut echoes.
- **Protect tension and hands-on detail**: preserve real pitfalls, numbers, trade-offs, and unresolved tensions in the author's thinking; never flatten nuanced trade-offs into neat textbook taxonomies.
- **Confirm structural cuts**: edit sentences in place; list any whole-paragraph deletions in your summary, and ask before removing sections or reordering headings unless structural surgery was requested.
