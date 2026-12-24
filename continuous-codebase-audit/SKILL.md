---
name: continuous-codebase-audit
description: Read an entire project file by file, find everything broken, inconsistent, inefficient, or no longer needed, fix and commit each fix, then start another audit pass and keep going until the user stops you. No sub-agents.
version: 1.0.0
author: BriarForge
license: MIT
---

# Continuous Codebase Audit

## The prompt

> Read this entire project and find everything that is broken, inconsistent,
> inefficient, or no longer needed. I want a very detailed search in which every
> code file is checked. Fix each issue and commit each fix. Do not use
> sub-agents. After the audit is done, start another audit and keep scanning the
> project and fixing it. Keep working all day and never stop.

## How to run it

1. **Inventory first.** List every code file in the project and keep a ledger of
   which files have been checked in the current pass. A file is not checked
   until it has actually been read, not skimmed from a search result.
2. **Check every file** for, in order:
   - broken: bugs, failing or missing error handling, dead references, code
     that cannot run as written;
   - inconsistent: naming, style, duplicated logic that has drifted, docs and
     comments that no longer match the code;
   - inefficient: needless work, repeated computation, allocations or I/O in
     hot paths, algorithms that do not scale with the data they handle;
   - no longer needed: dead code, unused dependencies, obsolete flags,
     configuration and files nothing references.
3. **Fix and commit each fix separately.** One issue, one fix, one commit with
   a message that says what was wrong and what changed. Run the project's
   build and tests for the touched area before committing; a fix that breaks
   the build is not a fix.
4. **Do not use sub-agents.** One agent reads, decides, fixes and commits, so
   context from earlier files informs later ones and nothing is checked twice
   or missed between agents.
5. **Loop.** When every file in the ledger is checked, start another audit pass
   from the beginning. Fixes change the code, so a file that was clean in the
   last pass may not be clean now, and issues that were invisible before a fix
   often become visible after it. Keep a short note per pass of what was found
   and fixed, so later passes do not re-litigate settled decisions.
6. **Never stop on your own.** Keep working all day. Do not end a pass with a
   summary and wait for instructions; start the next pass. Stop only when the
   user tells you to stop, or when continuing would require a decision only the
   user can make, such as deleting a feature, changing a public API, or
   spending money. In that case, record the question, move on to the next file,
   and keep auditing everything else.

## Guardrails

- Prefer the smallest fix that removes the issue. An audit pass is not a
  rewrite.
- Do not delete code you cannot show is unreferenced, and do not change
  behaviour you cannot test, without flagging it for the user instead.
- If a fix needs a dependency upgrade or a platform change, record it and move
  on rather than forcing it mid-audit.
- Keep commits buildable one by one, so any single commit can be reverted
  without unravelling the rest of the pass.
