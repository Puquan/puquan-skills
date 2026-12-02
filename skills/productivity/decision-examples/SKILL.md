---
name: decision-examples
description: Use this skill when a discussion has too many technical terms, hidden architectural tradeoffs, or abstract decision branches and the user needs concrete examples before deciding. Trigger when the user says they do not understand, asks for examples, asks what a decision means, asks which action is being discussed, or when you notice the conversation has become too implementation-heavy for a product or architecture decision.
---

# Decision Examples

Use this skill to turn a complex technical decision into concrete scenarios the user can reason about.

The goal is not to simplify the decision by hiding important tradeoffs. The goal is to make the tradeoff visible through examples, then return to a precise decision.

## When To Use

Use this skill when:

- The user says they do not understand the current explanation.
- The user asks "which action?", "what does that mean?", "give me an example", or similar.
- A decision involves source-of-truth boundaries, ownership, lifecycle states, permissions, data lineage, architecture layers, or user-facing workflow semantics.
- The discussion contains many implementation terms and the user needs to decide product or domain behavior.
- You are about to ask the user to choose between options but the options are still too abstract.

Do not use this skill just to add decorative examples after a clear answer. Use it when examples are needed for shared understanding.

## Operating Loop

1. Pause the decision.
2. Name the confusing term or decision in plain language.
3. Create one concrete scenario with realistic actors, objects, and events.
4. Show what happens under each option.
5. State what each option makes easy, what it hides, and what can go wrong.
6. Give your recommended option.
7. Ask the user to decide using the plain-language decision, not the implementation terms.

Keep the answer focused. One strong scenario is usually better than several weak ones.

## Explanation Pattern

Use this shape by default:

```markdown
举个具体场景。

[Scenario with real actors and concrete events.]

现在有两个选择。

**方案 A：[plain name]**
[What the user sees / what the system records / what happens later.]

优点：[short]
问题：[short]

**方案 B：[plain name]**
[What the user sees / what the system records / what happens later.]

优点：[short]
问题：[short]

我的推荐是 [A/B]，因为 [reason tied to the user's goal].

你要决策的问题其实是：
[One plain-language question.]
```

If there are more than two options, group them into two meaningful families first, then split further only if needed.

## Translation Rules

Translate implementation terms into decision language:

- `source_resource_type/id` -> "以后追溯时，系统记到哪一个具体来源"
- `source_kind` -> "这条数据是怎么采集或生成的"
- `source_system` -> "这条数据来自哪个业务场景或系统"
- `state transition` -> "用户做了哪个动作后，业务状态从哪里变到哪里"
- `idempotent` -> "重复执行不会制造第二份结果"
- `projection` -> "为了展示而整理出来的一种视图，不是新的事实源"
- `source of truth` -> "以后系统以哪份数据为准"
- `permission boundary` -> "谁可以做这个动作，谁只能看"

Do not dump a glossary. Translate only the terms needed for the current decision.

## Scenario Quality Bar

A good scenario includes:

- A named actor or role.
- A concrete object being changed or viewed.
- A before and after state.
- A later consequence, such as audit, display, rollback, duplicate data, permissions, or ownership.

Avoid:

- Abstract analogies unrelated to the domain.
- Toy examples that remove the real tradeoff.
- Repeating implementation terms with slightly simpler wording.
- Asking the user to decide before they can see the consequence.

## Recommendation Style

Always give a recommended answer after the examples.

Make the recommendation decisive but reversible in tone:

- "我的推荐是方案 B。"
- "原因是..."
- "如果你确认，我们就把 PRD/设计改成..."

Do not end with a vague "看你怎么选". The user asked for help deciding.

## Returning To The Main Task

After the user confirms:

1. Restate the confirmed decision in one sentence.
2. Apply it to the active document or plan if you are in a docs/design workflow.
3. Continue with the next unresolved decision.

