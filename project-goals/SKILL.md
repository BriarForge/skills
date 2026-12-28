---
name: project-goals
description: Define one measurable north-star number for a project and one concrete metric for each subsystem, with exact measurement methods, current baselines, and clear targets so coding agents can answer "is this good enough?" and iterate autonomously. Use when setting up project metrics, baselining current performance or reliability, scoping subsystem improvements, or checking whether a change actually moved the needle.
version: 1.0.0
author: McoreD
license: MIT

metadata:
  hermes:
    tags: [project-goals, metrics, baselines, benchmarks, subsystems, autonomy, evaluation]
    related_skills: [design-principles, empirical-research]
---

# project-goals

Answers one question: **"is this good enough?"**

Tell an agent `"make sign-up better"` and it guesses while you review. Tell it
`"sign-up under 1 min"` and it tries, measures, and tries again until the number moves.
Clear numbers turn vague polish requests into closed feedback loops.

This skill works alongside `design-principles` (answers "which one would you pick?")
and `empirical-research` (answers "should we even build this?").

## Where the file lives

Check the repository first for an existing goals or metrics document (for example
`docs/project-goals.md`, `GOALS.md`, or `.agents/project-goals.md`) and update it in
place. If none exists, create `docs/project-goals.md` and link to it from `AGENTS.md`.

## Workflow 1: Define and baseline the numbers

1. **Map the project into its whole + parts.** Identify:
   - **Whole project:** the single outcome that proves the project is working for users
     (for example: % of new users who send an invoice, capture-to-clipboard completion
     rate, weekly active workflows completed without error).
   - **Subsystems (typically 3 to 6):** the major parts that drive that outcome (for
     example: onboarding/sign-up, editor, delivery/email, capture pipeline, storage/sync,
     startup/packaging).

2. **Pick one primary number for each.** Every metric needs:
   - **Metric:** a real user-facing or operational outcome, not vanity activity (avoid
     lines of code, PR count, or raw test count).
   - **How to measure:** the exact command, benchmark, query, log script, or repeatable
     procedure so any agent gets the same reading.
   - **Today (baseline):** measured right now, with date and environment noted. If a
     metric cannot be measured yet, mark it `unmeasured` and specify the smallest
     instrumentation step needed to capture it. Never invent or guess a baseline.
   - **Goal (target):** a concrete threshold that answers "is this good enough?"
   - **Guardrail (optional):** one ceiling that must not regress while optimizing the
     primary number (for example: frame rate up without raising peak RAM above X MB).

3. **Measure today before changing code.** Run the measurement commands now and record
   real baseline numbers. If you only have a local proxy (for example synthetic frames
   instead of live user telemetry), label it honestly as a proxy and note what remains
   unmeasured.

4. **Write the document using this structure:**

   ```markdown
   # Project Goals

   Last measured: YYYY-MM-DD

   ## Whole Project
   - **North star:** <single outcome metric>
   - **Today:** <measured value + date/source>
   - **Goal:** <target threshold>
   - **How to measure:** `<exact command, query, or script>`

   ## Subsystems

   | Subsystem | Primary Metric | Today | Goal | Guardrail | How to Measure |
   |---|---|---|---|---|---|
   | Sign-up | Median time to complete sign-up | 3m 10s | < 1m 00s | Completion rate >= 85% | `scripts/bench-signup.sh` |
   | Editor | Crashes per week | 6 | 0 | p95 input latency < 16ms | Crash log query (`scripts/crash-count.sh`) |
   | Email | Invoices delivered on first try | 94.0% | >= 99.9% | Bounce alerts = 0 | Delivery log query |
   ```

5. **Confirm targets with the owner.** The owner sets the ambition and tradeoffs; the
   agent proposes the metrics, builds the measurement scripts, and collects the first
   honest baseline.

## Workflow 2: Use goals in the build loop

Whenever you work on a subsystem:

1. **Read the current goal and guardrail** from `project-goals.md`.
2. **Capture a fresh "before" reading** using the exact documented measurement method.
3. **Iterate against the number:** make a focused change, re-run the same measurement,
   and keep or revert based on real numbers.
4. **Stop when good enough:** once the goal is hit without breaching guardrails, stop
   polishing and ship. Avoid endless micro-optimizations that chase decimals nobody
   asked for.
5. **Report before vs after:** include the exact command, before value, after value,
   and any caveat (hardware, dataset, synthetic proxy) in the PR or summary.

## Workflow 3: Keep goals alive

- Update the `Today` baseline whenever a change shifts a metric meaningfully.
- When a goal is consistently met, either raise it for the next stage or lock it in as
  an automated CI regression check and focus on the next bottleneck.
- Feed new insights from `empirical-research` back into the subsystem table when a
  spike reveals a better metric or hidden bottleneck.

## Quality checks (anti-patterns to reject)

- **No number, no goal:** Rewrite "make search faster" as "p95 search latency < 150ms
  on 50k records".
- **Metric sprawl:** If a subsystem lists 6 metrics, pick the 1 that matters most and
  at most 1 guardrail.
- **Unreproducible readings:** Every number must state how it was measured and on what
  input/hardware so the next run is apples-to-apples.
- **Gaming the proxy:** If optimizing the metric makes the real product worse, fix the
  metric immediately rather than celebrating a green number.

## Credits

Inspired by `@poteto`'s three elemental agent skills post
(https://x.com/poteto) and `@Voxyz_ai`'s visual distillation
(https://x.com/Voxyz_ai).
