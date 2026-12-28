---
name: empirical-research
description: Evaluate new feature asks, ideas, or refactors against a project's design principles and project goals, validate the riskiest assumption with a tiny empirical spike or measurement, return an evidence-backed yes/no recommendation, feed findings back into those files, and run 5-decision blind holdout evals to measure agent autonomy. Use before building non-trivial asks, when prioritizing proposals, or when calibrating whether agents can make decisions on the owner's behalf.
version: 1.0.0
author: McoreD
license: MIT

metadata:
  hermes:
    tags: [empirical-research, product-discovery, spikes, validation, evals, autonomy, decision-making]
    related_skills: [design-principles, project-goals]
---

# empirical-research

Answers one question: **"should we even build this?"**

Most wasted engineering time comes from building something well that never fit the
product or never moved a metric. Before writing a full implementation for a new ask
(whether from a user or from the owner), test it against the project's
`design-principles` and `project-goals`, run the smallest possible empirical check, and
return **`yes, here's the proof`** or **`no, here's why`**.

This skill closes the loop across `design-principles` and `project-goals`, and provides
the blind holdout eval that tells you when an agent is calibrated enough to decide on
its own.

## Workflow 1: Evaluate a new ask (3-step gate)

### Step 1: Fits a principle?

Read the project's `design-principles.md` (see `design-principles`).

- Does the ask align with existing principles, or does it fight one?
- If it violates a principle (for example adding a duplicate surface when the principle
  is "one obvious way"), check whether there is a smaller framing that honors the
  principle. If not, stop early and recommend **No** with the principle cited (unless
  the owner explicitly wants to revisit the principle itself).

### Step 2: Moves the numbers?

Read the project's `project-goals.md` (see `project-goals`).

- Which overall or subsystem metric is this expected to move, and in what direction?
- What is the realistic size of the impact vs the maintenance and complexity cost?
- Could it hurt any guardrail (latency, memory, reliability, UI clutter)?
- If it moves no tracked number, ask honestly whether it is distraction or whether
  `project-goals.md` is missing an important metric.

### Step 3: Build a tiny version, measure

Never speculate when you can test cheaply. Design the smallest empirical check that
could falsify the idea:

- **Performance / reliability idea:** run a benchmark or throwaway prototype on real
  data and measure before vs after.
- **UX / workflow idea:** build a minimal vertical slice or spike (throwaway branch or
  isolated script), test it end-to-end, and time or count the real friction points.
- **User demand / bug impact idea:** check real logs, issue frequency, crash counts, or
  usage data instead of assuming volume.

Timebox the spike. If the smallest proof cannot be built quickly, cut scope until it
tests only the riskiest assumption. Keep throwaway spike code out of `main`.

### Step 4: Return a crisp verdict

Report in one short, scannable brief:

- **Verdict:** **`Yes, here's the proof`** or **`No, here's why`** (no wishy-washy "it
  depends" without committing to a call).
- **Principle check:** which principles it aligns with or violates.
- **Goal check:** which metric(s) it affects and any guardrail impact.
- **Empirical evidence:** exact measurements, prototype observations, or data queries
  (and explicitly state anything that could not be measured).
- **Next step:** if Yes, the smallest shippable scope; if No, the cheaper alternative or
  what evidence would flip the answer.

### Step 5: Feed what you learned back into pages 1 and 2

Every investigation teaches you something about the product. Before closing:

- Update `design-principles.md` if the research clarified a boundary or added a sharp
  Yes/No example.
- Update `project-goals.md` if you discovered a new baseline, a better way to measure a
  subsystem, or a guardrail that matters.

## Workflow 2: Get out of the loop (5-decision blind holdout eval)

Early on, the owner stays in the loop: the agent asks, the owner answers, and **every
correction goes into `design-principles.md` and `project-goals.md`**.

To test whether those files are now strong enough for the agent to make routine calls
autonomously, run a blind holdout eval:

1. **Select 5 past decisions.** Pick 5 real historical asks from git log, PRs, or
   issues with clear outcomes (mix of "shipped / said yes" and "cut / said no").
2. **Prepare blind prompts.** For each of the 5 decisions, write only the original
   problem statement or ask as it existed *before* the decision was made. Strip commit
   messages, PR verdicts, and code written after that point.
3. **Run a fresh agent blind.** Start a clean agent/sub-context whose only project
   context is `design-principles.md`, `project-goals.md`, and the 5 sanitized asks (do
   not let it inspect the commits or PRs that reveal the answers). Ask it to output
   `Yes` or `No`, its chosen approach, and which principles/goals drove the call.
4. **Score against reality.** Compare all 5 picks against what the owner actually
   decided:

   | # | Past Ask | Owner Pick | Fresh Agent Pick | Match? | Gap in Files |
   |---|---|---|---|---|---|
   | 1 | ... | No | No | Yes | None |
   | 2 | ... | Yes (scoped) | No | No | Missing threshold in Principle 3 |

5. **Fix the files, not just the prompt.** For every miss, identify what was missing or
   ambiguous in `design-principles.md` or `project-goals.md` and patch those files.
   Re-run on a fresh set of 5 held-out decisions later (never overfit to the same 5).
6. **Graduate autonomy gradually.** When a fresh agent consistently matches the owner's
   calls on held-out decisions (for example 4/5 or 5/5 with matching reasoning), let
   agents make routine reversible calls in that area without blocking on human approval,
   while keeping humans in the loop for irreversible or high-blast-radius changes.

## Quality checks (anti-patterns to reject)

- **Building before proving:** A spike is for learning, not sneaking a full PR in under
  the guise of research.
- **Confirmation bias:** State up front what measurement would make you say **No**.
- **Chat-only corrections:** If the owner corrects a call and you do not update
  `design-principles.md` or `project-goals.md`, the next session will make the exact
  same mistake.
- **Contaminated holdout eval:** If the fresh agent can read the answer commit or git
  history for the 5 hidden decisions, the eval proves nothing.

## Credits

Inspired by `@poteto`'s three elemental agent skills post
(https://x.com/poteto) and `@Voxyz_ai`'s visual distillation
(https://x.com/Voxyz_ai).
