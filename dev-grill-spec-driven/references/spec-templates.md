# Spec templates

Templates for the files written in Stage 0 (constitution) and Stage 2 (feature spec).
`$SPECS` defaults to `specs/`.

## Constitution (once per project)

### `$SPECS/mission.md`

```markdown
# <Product> Mission

## Overview
What the product is and does, in a few numbered capabilities.

## Motivation
The problem, who has it, and the specific gaps the product closes.

## Target audience
Primary and secondary users; what each needs from the product.

## Principles
Non-negotiables that every feature must respect (tone, privacy, accessibility, ...).
```

### `$SPECS/tech-stack.md`

```markdown
# Tech Stack

- Language / runtime: ... (versions pinned)
- Framework(s): ...
- Data: ...
- Testing: <framework> - `<test command>`, `<typecheck command>`
- Styling / UI rules: ... (e.g. responsive design required)
- Conventions: file layout, naming, component boundaries
- Dependency policy: no new dependencies without approval
```

### `$SPECS/roadmap.md`

```markdown
# Roadmap

Phases are intentionally small: each is a shippable slice, independently reviewable and testable.

## Phase 1 — <Name>
- [ ] ...
- [ ] ...

## Phase 2 — <Name>
- [ ] ...
```

## Feature spec: `$SPECS/YYYY-MM-DD-<feature-name>/`

### `requirements.md`

```markdown
# <Feature> — Requirements

Roadmap phase: <N — name> · Branch: <branch> · Issue: <link or none>

## Problem Statement
The problem, from the user's perspective.

## Solution
The solution, from the user's perspective.

## Scope
Included:
- ...
Not included:
- ...

| Field / data | Type | Rules |
|---|---|---|
| ... | ... | ... |

## User Stories
1. As a <actor>, I want <feature>, so that <benefit>
2. ...
(Extensive: cover every aspect of the feature, including errors and edge cases.)

## Decisions
Each decision settled in the grill, with the reason:
- <decision> — because <reason>
Cover modules built or changed and their interfaces, schema changes, API contracts,
architecture, specific interactions. No file paths or code, except a trimmed
prototype snippet that pins a decision (mark it as from a prototype).

## Testing Decisions
- What a good test is here: external behaviour only, not implementation details
- Seam(s) the feature is tested at (prefer existing, highest possible, ideally one)
- Modules under test
- Prior art: similar tests already in the codebase

## Context
Tone and copy rules, stack pointers (`tech-stack.md`), existing patterns to follow,
constraints, and open questions deliberately left for later.

## Out of Scope
What this spec does not do, and where it goes instead (later phase, never).

## Further Notes
Anything else.
```

### `plan.md`

```markdown
# <Feature> — Plan

Each group is independently implementable and leaves tests passing.

## 1. <Group, e.g. Data>
- [ ] 1.1 ...
- [ ] 1.2 ...

## 2. <Group, e.g. Components>
- [ ] 2.1 ...

## 3. <Group, e.g. Page & Route>
- [ ] 3.1 ...

## 4. <Group, e.g. Navigation>
- [ ] 4.1 ...

## 5. Tests
- [ ] 5.1 ...
```

### `validation.md`

```markdown
# <Feature> — Validation

## Automated
- `<test command>` exits 0
- `<typecheck command>` exits 0
- Specific assertions that must exist: ...

## Manual
1. Walkthrough: steps and what must be seen
2. Behaviour: ...
3. Edge cases: empty, invalid, large, unauthorised, ...
4. Responsive / accessibility checks if UI

## Tone check
User-facing copy follows the rules in `mission.md` (if the feature has copy).

## Definition of Done
- [ ] All automated checks pass
- [ ] All manual checks pass
- [ ] Spec matches what was built
- [ ] Roadmap phase ticked, changelog updated

## Not required
What is deliberately not checked in this phase.

## Waivers
(Any Definition-of-Done item the user waived, with date and reason.)
```
