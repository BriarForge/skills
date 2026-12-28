---
name: design-principles
description: Distill a project's recurring product and engineering decisions into 5-7 durable, evidence-backed design principles so coding agents can answer "which one would you pick?" consistently without asking the same kind of question repeatedly. Use when bootstrapping a project's decision guide from git history, resolving design tradeoffs, pushing back on scope creep, or updating principles after an owner correction.
version: 1.0.0
author: McoreD
license: MIT

metadata:
  hermes:
    tags: [design-principles, product-decisions, architecture, autonomy, git-history, tradeoffs, governance]
    related_skills: [project-goals, empirical-research]
---

# design-principles

Answers one question: **"which one would you pick?"**

A rule (`"don't touch the menu"`) answers one question. A principle (`"one obvious way
to do each thing"`) answers the next hundred. Once an agent has the principles behind
your past yes/no calls, it can reject an unnecessary "Advanced" tab, skip a second menu,
and pick the simpler UI or API on its own.

This skill works alongside `project-goals` (answers "is this good enough?") and
`empirical-research` (answers "should we even build this?").

## Where the file lives

Check the repository first for an existing principles document (for example
`docs/design-principles.md`, `DESIGN_PRINCIPLES.md`, or `.agents/design-principles.md`)
and update it in place. If none exists, create `docs/design-principles.md` (or ask
where the owner prefers it only if the repo has a custom docs layout) and link to it
from `AGENTS.md` so every future session loads it automatically.

## Workflow 1: Bootstrap principles from real history

Do not invent generic ideals out of thin air. Extract principles from decisions the
owner has already made.

1. **Read real evidence.** Inspect the last ~100 commits, merged and closed PRs,
   issues, ADRs, and review comments:

   ```bash
   git log -n 100 --stat --no-merges
   ```

   Look specifically for:
   - features, settings, pop-ups, flags, or abstractions that were removed or cut;
   - proposals or PRs that were rejected or simplified;
   - repeated review feedback where the owner nudged the work in the same direction;
   - tradeoffs where one quality consistently beat another (for example speed over
     configurability, native OS conventions over custom chrome, one workflow over three).

2. **Distill into 5 to 7 sharp principles.** Fewer than 3 leaves too many gaps; more
   than 7 turns into a forgotten wall of text. Each principle must:
   - fit in one memorable sentence;
   - take a clear side (if nobody would ever argue for the opposite, it is a platitude,
     not a principle);
   - cite the commits, PRs, or issues that prove it;
   - list 2-3 concrete "Yes / No" examples showing what it approves and what it blocks.

3. **Write the document using this structure:**

   ```markdown
   # Design Principles

   Last updated: YYYY-MM-DD

   ## 1. <Short, sharp principle statement>

   - **Why:** What breaks or gets worse when we violate this.
   - **Proof in history:** `<commit-sha>` (removed extra settings panel), `<commit-sha>` (collapsed three export buttons into one).
   - **Say yes to:** One clear default path that handles 90% of uses.
   - **Say no to:** Duplicate menus, "Advanced" tabs, or parallel ways to do the same task.
   ```

4. **Review with the owner.** Present the draft principles with their commit proof and
   ask the owner to cut, sharpen, or reorder them. Stay closely in the loop early on:
   five sharp principles the owner genuinely stands behind beat fifteen generated ones.

## Workflow 2: Apply principles to a new question

Whenever you face a product, UX, or architecture fork (adding a setting, splitting a
screen, introducing an abstraction, choosing a default):

1. Read the project's `design-principles.md`.
2. Check which principle(s) apply.
3. Commit to the choice that fits, and cite the principle explicitly in your reasoning
   or PR description (for example: *"Skipped adding a second toggle here per Principle 1:
   one obvious way to do each thing."*).
4. If two principles genuinely conflict, or no principle covers the fork, do not guess
   silently. Present the two options, name the tension in 2-3 lines, recommend one, and
   ask the owner.

## Workflow 3: Capture corrections so they stick

Every time the owner overrides your choice or clarifies a preference:

1. Do not leave the lesson buried in chat history.
2. Either add the decision as a new concrete example under an existing principle, or
   propose sharpening/adding a principle if a real gap showed up.
3. Periodically test whether the file is actually enough for autonomous decisions using
   the 5-decision holdout eval in `empirical-research`.

## Quality checks (anti-patterns to reject)

- **Platitude test:** Replace "keep it clean, fast, and user-friendly" with the real
  tradeoff it makes (for example "prefer instant startup over plug-in extensibility").
- **Rule vs principle test:** If a bullet only applies to one file, button, or bug
  (`"never put a spinner in the sidebar"`), ask what broader principle produced it and
  demote the specific case to an example under that principle.
- **Unproven taste:** Never fabricate commit SHAs or claim a pattern exists when history
  is empty. For a brand-new repo with no commit history yet, interview the owner with
  5 concrete tradeoff questions and mark the proof as `"initial owner call (YYYY-MM-DD)"`.

## Credits

Inspired by `@poteto`'s three elemental agent skills post
(https://x.com/poteto) and `@Voxyz_ai`'s visual distillation
(https://x.com/Voxyz_ai).
