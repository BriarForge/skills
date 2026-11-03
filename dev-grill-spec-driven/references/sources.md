# Sources

This skill joins two published workflows. Text here is a rewrite, not a copy.

## Matt Pocock — skills (MIT)

<https://github.com/mattpocock/skills>

- `skills/productivity/grill-me` → calls `grilling`: interview as a design tree,
  ask the whole frontier per round, numbered questions with recommended answers,
  facts are the agent's job and decisions are the user's, done when the frontier is
  empty and the user confirms. → **Stage 1**.
- `skills/engineering/to-spec`: synthesise the conversation into a spec with no new
  interview; sketch testing seams (existing, highest, fewest); template of Problem,
  Solution, User Stories, Implementation Decisions, Testing Decisions, Out of Scope,
  Further Notes; publish to the issue tracker. → **Stage 2** (`requirements.md`; the
  issue tracker is optional here).
- `skills/engineering/implement-spec`: task-graph frontier, fresh sub-agent per
  ticket in its own worktree, code review at the end. → informs the parallel option
  in **Stage 3** and the review in **Stage 4**.

## DeepLearning.AI + JetBrains — Spec-Driven Development with Coding Agents

Course: <https://learn.deeplearning.ai/courses/spec-driven-development-with-coding-agents/information>
Companion files: <https://github.com/https-deeplearning-ai/sc-spec-driven-development-files>

- Lessons 5/11: the **constitution** — `specs/mission.md`, `tech-stack.md`,
  `roadmap.md` in very small phases; interview on mission, audience, stack gaps.
  → **Stage 0**.
- Lessons 5/12 and `skills/feature-spec`: next roadmap phase, branch, interview
  before writing, `specs/YYYY-MM-DD-<name>/` with `plan.md` (numbered task groups),
  `requirements.md` (scope, decisions, context), `validation.md` (how to know it can
  be merged). → **Stage 2**.
- Lessons 6–7: implement task groups; update the spec when the implementation
  changes; tick the roadmap, commit, merge, delete the branch. → **Stages 3 and 5**.
- Lesson 8: cross-cutting changes (testing framework, responsive design) go into
  the constitution and are back-ported to all specs; `changelog` skill. → **Stage 5**.
- Lesson 9: deep review with sub-agents from three perspectives. → **Stage 4**.
- Lesson 10: "did you find anything that needs clarification in the specs?" →
  **Stage 4** step 4.
- Lesson 12 (legacy): build the constitution from an existing codebase. → **Stage 0**.

## What the combination changes

| SDD course alone | Grill alone | This skill |
|---|---|---|
| 3 fixed questions (Scope / Decisions / Context) | Unbounded design-tree interview | Design-tree grill that must cover the SDD axes plus testing seams |
| Spec as 3 repo files | Spec as one issue | 3 repo files; issue optional |
| Implement + validate + merge | Stops at the spec (or separate `implement-spec`) | Runs through to merge and replanning |
