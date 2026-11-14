# Research notes

What the method rests on, gathered November 2026. Vendor numbers are vendor numbers; treat
them as direction, not proof.

## Planner/worker splits work when the planner specifies precisely

- **Cursor's agent swarm (2026).** Frontier planners decomposed goals and made design
  decisions; cheaper worker models wrote the code and used 69-90%+ of tokens. An Opus planner
  with cheap workers cost about $1.3k against $10.6k for a frontier model alone, at comparable
  results. What made it work: decisions recorded in shared design documents tied to code by
  compile-time checks, a capped "field guide" of lessons given to every new agent, a neutral
  integrator, several uncorrelated reviewers. Cursor's conclusion: specifying intent accurately
  was the main constraint. Failure modes of the earlier version: two planners building the same
  feature differently, overlapping edits, tens of thousands of merge conflicts.
  https://the-decoder.com/cursors-agent-swarm-suggests-cheaper-models-can-handle-most-coding-when-frontier-models-plan-the-work/
- **Planning-after-Trial (PaT, ACL 2026, POSTECH / Microsoft Research Asia).** Let the cheap
  model try first and call the strong planner only when verification fails. A heterogeneous
  setup matched a large model's pass rate at about 69% lower cost; planning up front wastes
  compute on problems the cheap model already solves.
  https://www.microsoft.com/en-us/research/wp-content/uploads/2026/05/acl26_PaTCodeGen2.pdf
- **COPE (arXiv 2506.11578).** A planner's plan guiding a smaller executor beat the larger
  model alone on MATH-500 at about 45% lower cost. https://arxiv.org/abs/2506.11578
- **Aider architect/editor mode.** A strong architect plus a separate editor set records with
  strong editors (o1-preview + DeepSeek 85%, R1 + Sonnet 64% polyglot), but a weak editor did
  not improve on the architect alone. Lesson: the editor's quality still caps the result, so
  the scaffold has to remove the decisions the editor would get wrong.
  https://aider.chat/2024/09/26/architect.html , https://aider.chat/2025/01/24/r1-sonnet.html

## Briefs must be complete

- **Anthropic, multi-agent research system.** Each subagent needs an objective, an output
  format, guidance on tools and sources, and clear task boundaries. Short briefs led to
  misread tasks, duplicated work and gaps.
  https://www.anthropic.com/engineering/multi-agent-research-system

## Plans as typed artefacts, validated before and after

- **"LLM as compiler" plan/execution separation.** Emit the whole plan as a typed, validated
  artefact; constrain the executor to known operations; validate each step's output. Residual
  errors came from the planner routing around the constraints, so keep the registry complete.
  https://tianpan.co/blog/2026/05/04/llm-as-compiler-plan-generation-execution-separation
  In code, the typed artefact is the scaffold: signatures, types and tests the compiler and
  test runner enforce.

## Signature + docstring + tests is the format models are trained on

HumanEval, MBPP and their EvalPlus variants all present a function signature with a
docstring and judge by unit tests; EvalPlus showed that thin test suites overrate
correctness, which is why the skill adds holdout tests.
https://arxiv.org/abs/2107.03374 , https://arxiv.org/abs/2305.01210

## The cost trap

Reading code is the expensive part. A coordinator that re-reads everything the worker
touched, or a worker that has to rediscover what the coordinator already read, can cost more
than the frontier model doing the work alone. Hence: the coordinator pastes the context the
worker needs, and reviews the diff, not the whole module.
https://zeli.app/story/48916512

## MiniMax M3

Released 1 June 2026, open weights, 1M-token context (sparse attention), native
multimodality, thinking toggle per request. Vendor-reported SWE-Bench Pro 59.0% and
Terminal-Bench 2.1 66.0%, against roughly 69% and 75% reported for a current Opus. Recommended
with MiniMax Code (`mcode`), which was trained alongside it. Independent testing on real
workloads is still thin. Practical reading: strong enough to implement well-specified units
reliably, weaker at long open-ended design, which is the split this skill uses.
https://minimax.io/blog/minimax-m3 , https://theaitrack.com/?p=36868

## What is inference, not measured

No study found isolates "stub files with empty methods" against "prose spec only" for a
weaker model. The recommendation to scaffold in code combines the results above: models are
best at signature+docstring+test completion, compilers and tests enforce what prose cannot,
and every decision removed from the worker removes a branch where it can go wrong. Measure it
on your own work: keep the field guide and note first-pass gate rates per worker.
