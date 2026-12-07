---
name: plain-decision
description: Turn abstract technical choices into plain language and concrete consequences before deciding. Use when the user is confused, asks for examples or differences, or faces jargon-heavy options.
---

# Plain Decision

Make a real technical or product tradeoff visible in plain language so the user can decide confidently, without hiding what actually changes or breaks. Match the user's conversation language.

## Process

1. **Pause the choice and name the real question.** Strip internal implementation labels that do not change what the user experiences or maintains. Translate only the terms required for *this* decision into the real-world consequence each term controls.
2. **Ground the options using the lens that fits the decision:**
   - **Product, domain, data, or state choices** → walk through **one concrete scenario** with a realistic actor, a specific object, a before/after state, and a downstream consequence (audit, duplicate data, rollback, permissions, or UI behavior).
   - **Architecture, workflow, or tooling choices** → compare **what concretely changes in daily work** under each option (what gets easier, what new cost or failure mode appears next month).
3. **Compress the choice set.** Compare at most 2–3 genuinely distinct options. When more exist, group them into two meaningful directions first and split further only if needed.
4. **Show each option's concrete outcome.** For every option, state in plain words: what happens, what it makes easy, and what it costs or risks. Avoid toy analogies that erase the real tradeoff.
5. **Take a clear stance and close with one plain question.** Recommend one option tied directly to the user's stated goal, name what will change once they confirm, and end with one plain-language decision question (never a vague "up to you").

**Completion criterion:** the user can see what concretely differs between options without reading implementation jargon, sees your clear recommendation and reason, and has one plain question to answer.

## After Confirmation

1. Restate the settled decision in one plain sentence.
2. Apply it to the active doc, plan, or task.
3. Move directly to the next open decision.
