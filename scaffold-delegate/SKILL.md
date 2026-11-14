---
name: scaffold-delegate
description: A frontier coordinator (Opus, GPT, Fable) makes every design decision itself and writes it down as compiling code - types, interfaces, stub methods marked WORKER-TODO, contract docstrings and frozen tests - then hands a weaker or cheaper coding agent (MiniMax M3 through mcode, Sonnet, Haiku, Grok, Codex mini, a local model) small fill-in-the-body work orders, gates every result mechanically (allowed files, locked tests and interfaces, no stubs left, holdout tests), reviews the diff and escalates units that fail. Use when pairing a strong model with one or more weaker coding workers, when the user says "scaffold and delegate", "let MiniMax fill it in", "stubs for the worker", "make the cheap model's code as good as yours", or wants to cut frontier spend without lowering code quality.
version: 1.0.0
author: Claude Code (Opus 5.5) for McoreD
license: MIT

metadata:
  hermes:
    tags: [orchestration, delegation, multi-agent, coordinator, worker, minimax, mcode, scaffolding, stubs, interfaces, contracts, tdd, code-review, cost]
    related_skills: [dev-grill-spec-driven]
---

# scaffold-delegate

A weaker coding model rarely fails because it cannot write a loop. It fails because it has
to *decide* something: where code goes, what an API looks like, which edge case matters,
which library exists, how errors flow, when it is done. Each decision is a chance to go down
a wrong path, and it compounds.

This skill moves every decision to the frontier coordinator and turns it into an artefact
the worker cannot misread: **code that compiles, with empty bodies, and tests that say what
"done" means.** The worker's job shrinks to filling in local method bodies until a command
goes green. The coordinator then checks the result mechanically and reads the diff.

The evidence behind this, with its limits, is in [references/research.md](references/research.md).
Short version: planner/worker splits reach frontier-level results at a fraction of the cost
*when the planner specifies intent precisely*, the worker's scope is narrow, and output is
verified - and they fail through vague briefs, overlapping scopes and unverified "done".

## Roles

| Coordinator (frontier) owns | Worker (weaker model) owns |
|---|---|
| Reading the codebase, choosing the design | Method bodies inside the stubs it was given |
| Module boundaries, types, signatures, error model | Private helpers inside its allowed files |
| Which existing APIs to reuse (quoted exactly) | Running the verify command and fixing its own failures |
| Tests, fixtures, holdout tests | A short report in the required format |
| Concurrency, security, persistence, migrations, deps | - |
| Integration, final review, commit | - |

The worker never adds dependencies, changes a signature, edits a test, touches a file
outside its list, commits, or "improves" anything it was not asked to.

## When to delegate a unit, and when not to

Delegate a unit when **all** hold:

- Its contract fits in a signature plus a docstring a reader could implement without asking a question.
- A command the coordinator wrote can prove it correct (tests, type check, golden file, screenshot diff).
- It touches 1-3 files and is roughly 20-200 new lines.
- It is not mostly a design decision in disguise.

Keep it with the coordinator when it is: the architecture itself, a shared or cross-cutting
file, concurrency or lifetime logic, security, auth, credentials, data migrations, dependency
choices, anything whose correctness you could not write a test for, or a unit the worker
already failed twice.

When unsure, use **trial first, plan on failure**: give the worker a well-scaffolded unit
with no extra hand-holding, and only spend coordinator effort (smaller split, pseudocode,
or writing it yourself) on the units that fail the gate. Most leaf units pass first time;
the expensive planning goes where it is needed.

## Workflow

### 1. Understand and decide (coordinator)

Read what you need, settle the design, and write a short design note (it can live in the
work order): the data flow, the error model, the names. If the requirement is ambiguous,
resolve it with the user now; a worker will resolve it badly.

### 2. Scaffold in real code

Write the skeleton into the repository so it **compiles and is wired in**:

- Types, interfaces, enums, constants, error types: complete, final.
- Every function the worker will write: full signature, a contract docstring
  (purpose, params, returns, raises/errors, pre/postconditions, complexity if it matters,
  one worked example), and a body that fails loudly with the marker `WORKER-TODO`, e.g.
  `raise NotImplementedError("WORKER-TODO: parse_header")`.
- Callers already call the stubs, so integration is not the worker's problem.
- Where the language allows, put the interface in a file the worker may not edit
  (header, `.d.ts`, Protocol/ABC module, trait, C# interface) and the bodies in a file it may.
- Inline `# WORKER-NOTE:` hints only where a trap is non-obvious ("input may be empty",
  "use the existing `retry()` helper in util/net.py, not a new loop").

Patterns per language: [references/scaffold-patterns.md](references/scaffold-patterns.md).

### 3. Write the tests first

Tests are the real specification for a weaker model; prose is a hint.

- Visible tests, given to the worker: happy path, each documented error, edge cases named in the docstring.
- **Holdout tests**, kept outside the worker's working directory and never mentioned in the brief:
  a few extra cases that catch hard-coded answers and overfitting to the visible tests.
- Run the suite now. It must fail **only** with `WORKER-TODO`. If anything else fails, the scaffold is wrong; fix it before delegating.

### 4. Snapshot and slice

Take a baseline the gate will diff against:

```bash
GATE=<this skill's folder>/scripts/gate.sh   # e.g. ~/.claude/skills/scaffold-delegate/scripts/gate.sh
BASE=$("$GATE" snapshot)      # tree id of the scaffolded working tree; does not commit or touch the index
```

(Or commit the scaffold and use the commit as base, if the repo's branch rules allow.)

Cut the work into units with **disjoint file ownership**. Parallel workers never share an
editable file. Order units so a unit's dependencies are already implemented or are stubs
with a stable signature.

### 5. Brief each unit with a work order

Use [references/work-order.md](references/work-order.md). Every work order states: goal in one
sentence, files it may edit, files it may read, files it must not touch, the stubs to fill,
the exact existing APIs to use (pasted signatures, not "the usual helper"), the visible
tests, the verify command, the forbidden moves, known pitfalls for this worker, and the
report format. Paste what it must know; do not make it go and discover it.

Context is not free even for a 1M-token model: more unrelated code means more chances to
copy the wrong pattern. Give the stubs, their direct dependencies and one good example of
house style, nothing else.

### 6. Dispatch

Run the worker through its CLI or the runtime's delegation tool. Commands for `mcode`
(MiniMax M3), Claude Code, Codex, Grok and generic CLIs are in
[references/worker-adapters.md](references/worker-adapters.md). Always: a timeout, a step cap,
the narrowest permission mode that can still edit files and run the verify command, and
no git writes.

### 7. Gate mechanically, then read

```bash
"$GATE" check --base "$BASE" \
  --allow 'src/parser/impl.py' \
  --lock 'tests/**' --lock 'src/parser/api.py' \
  --run 'pytest -q tests/parser' \
  --run 'pytest -q /path/outside/worker/cwd/holdout_parser.py'
```

Generated files (`__pycache__`, `node_modules`, test caches) are skipped; add more with
`--ignore`. The gate fails on: a changed file outside `--allow`, any change to a `--lock` path, any
`WORKER-TODO` left in allowed files, new skip/ignore/disable markers in added lines, or a
failing `--run` command. Run it yourself; a worker's "all tests pass" is a claim, not evidence.

Then read the whole diff. Look for what tests miss (in testing, an M3 result that passed
every visible and holdout test still quietly accepted floats and bools where the contract
said `int`): swallowed errors, hard-coded values,
duplicated helpers that already exist, needless abstraction, quadratic loops on real data
sizes, logging of secrets, behaviour that matches the test but not the docstring.

### 8. Correct, escalate, or accept

- **Small, proven defect:** send one precise correction to the same worker session
  (`mcode exec --continue`, or the runtime's follow-up), quoting the failing output and the
  exact expectation. One issue per round.
- **Failed the gate twice:** stop sending it back. Either re-scaffold the unit smaller
  (split the function, add pseudocode for the hard step, add the test that shows the trap)
  and delegate once more, or write it yourself. Do not let a worker loop.
- **Tiny fix (a line or two):** do it yourself; a round trip costs more.
- **Accepted:** integrate, run the full build and tests, commit under the repo's rules.

### 9. Keep a field guide

Keep a short, capped list (about 30 lines) of mistakes each worker model actually made in
this project and the brief line that prevented them next time. Paste the relevant lines
into the "Known pitfalls" section of every new work order. Prune lines that stop being
needed. This is how the briefs get better than generic advice.

## Generic pitfalls of weaker coding models

Assume these until the field guide says otherwise, and put the relevant ones in every brief:

1. Edits or deletes tests, or adds skips, to make them pass.
2. Changes a signature or return type "to make it work".
3. Invents an API or library function that does not exist; adds a dependency.
4. Wraps everything in try/except and returns a default, hiding the failure.
5. Hard-codes the visible test inputs.
6. Leaves a stub, a `TODO`, or a `pass` and reports success.
7. Rewrites or reformats code outside the stubs; "refactors while there".
8. Builds a framework for a two-line job; adds options nobody asked for.
9. Reports "done" without running the verify command, or runs a different command.
10. On a second attempt, discards the first attempt's correct parts.

The scaffold and the gate defend against 1-7 and 9 mechanically. The brief and your diff
review cover 8 and 10.

## Many workers

- One coordinator owns the shared build, shared files, integration order and commits.
- Disjoint `--allow` sets per worker; check them for overlap before dispatch.
- Run independent units in parallel; serialise anything that rebuilds a shared binary.
- Prefer a strong worker (Sonnet-class) for units with tricky logic and a cheap worker for
  mechanical ones (mapping, validation, formatting, CRUD, parsers with a full test table).
- If a worker reviewer is used, use a different model from the implementer and ask for
  findings with a reproducer, not opinions.

## Done means

- Gate passes on the coordinator's run, including holdout tests.
- The coordinator has read every changed line.
- Full project build and tests pass after integration.
- No `WORKER-TODO` anywhere in the tree.
- The report to the user names which units each worker wrote, which failed and were
  escalated, and what was verified.
