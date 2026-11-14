# Work order template

Paste this, filled in, as the worker's whole prompt. Keep every section; write "none" when a
section is empty so the worker knows it was considered. Paste code, do not describe it.

```text
WORK ORDER <id>: <one-sentence goal>

You are filling in method bodies inside a scaffold that a senior engineer already designed.
The design is final. Your job is to make the stubs below work and make the verify command pass.

## Repository
<absolute path of the worker's working directory>

## Stubs to implement
Each stub raises an error containing WORKER-TODO. Replace each such body with a working
implementation that satisfies its docstring. Do not change any signature, decorator, type or
docstring.
- <file>:<symbol>
- <file>:<symbol>

## Files
- You may edit: <exact paths>. You may add private helper functions inside these files only.
- Read for context: <exact paths>
- Do not edit, create, rename or delete anything else. In particular: tests, interfaces,
  build files, dependency manifests, lockfiles, configuration.

## Existing APIs you must use
<Paste the exact signatures and one-line behaviour of every helper, type or library call the
implementation needs. If a needed API is not listed here, do not invent one: stop and report it.>

## Style example
<One short existing function from this codebase that shows error handling, naming and logging
style. Match it.>

## Behaviour notes
<Only what the docstrings and tests do not already say: data sizes, ordering, encoding,
which errors to propagate vs handle, performance bound.>

## Visible tests
<paths of the tests that exercise these stubs>

## Verify
Run exactly this, from the repository root, and repeat until it passes:
    <command>
If it still fails after a reasonable attempt, stop and report the failing output. Do not
weaken the test or work around it.

## Forbidden
- Editing, skipping, deleting or disabling any test or assertion.
- Changing any signature, type, public name or docstring.
- Adding dependencies, imports of packages not already used in the project, or network calls.
- Catching broad errors to return a default. Let unexpected errors propagate unless the docstring says otherwise.
- Hard-coding values from the tests.
- Leaving any WORKER-TODO, TODO, pass-only body or placeholder.
- Reformatting or refactoring code outside the stub bodies.
- Any git command that changes state (add, commit, stash, checkout, reset, push).

## Known pitfalls for this worker
<lines from the project's field guide that apply to this unit>

## Report (final message, nothing else)
STATUS: done | blocked
FILES CHANGED: <list>
VERIFY: <the exact command you ran> -> <pass/fail, last lines of output>
NOTES: <at most 5 lines: assumptions, anything that looked wrong in the scaffold, any missing API>
```

## Correction message (second round)

Send to the same session so the worker keeps its context. One issue per message.

```text
CORRECTION for WORK ORDER <id>.
Problem: <what is wrong, one sentence>
Evidence: <failing test name and output, or the diff hunk>
Expected: <exact behaviour, with an example input and output>
Change only <file>:<symbol>. Run the verify command again and report in the same format.
```

## Escalation re-brief (after two failed rounds)

Do not resend the same order. Change the scaffold, then brief again:

- Split the failing function into two or three smaller stubs with their own docstrings.
- Add pseudocode for the step it got wrong as a `WORKER-NOTE` comment.
- Add the test that demonstrates the trap it fell into.
- Or implement it yourself and move on.
