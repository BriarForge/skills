# Worker adapters

How to hand a work order to a worker and get the result back. Write the work order to a
file first; pass it on stdin so quoting cannot break it. Check each CLI's `--help` on your
machine: flags change between versions.

Common rules for every adapter:

- Set a wall-clock timeout and, where offered, a step limit.
- Use the narrowest permission mode that can still edit files and run the verify command.
  If only a "full" mode works headless, run the worker in a separate git worktree or a
  container, never in a checkout with someone else's unfinished work.
- The worker makes no git writes. The coordinator commits.
- Capture the final message to a file and parse the `STATUS:` report.
- Run independent workers in parallel; serialise ones that rebuild the same binary.

## MiniMax M3 via MiniMax Code (`mcode`)

```bash
mcode exec --cwd "$REPO" --prompt-mode coding --permission smart \
  --timeout 15m --max-steps 80 \
  -o "$OUT/wo-12.txt" --input - < "$OUT/wo-12.md"

# correction round, same session and context:
mcode exec --cwd "$REPO" --continue --prompt-mode coding --permission smart \
  --timeout 10m -o "$OUT/wo-12-r2.txt" --input - < "$OUT/wo-12-fix.md"
```

- `--prompt-mode coding` selects the coding agent prompt.
- Pass `--permission` explicitly; some wrappers default `exec` to `full`.
- Under `smart`, a headless run cannot answer permission prompts, so some shell commands are
  refused (`HOST_CAPABILITY_UNAVAILABLE`). In testing (mcode 0.7.4) the worker still edited
  its file and ran the verify command through another path, and said so in its report. If a
  run is blocked outright, use `--permission full` in a disposable worktree, not in a shared checkout.
- Expect minutes, not seconds: a two-function unit took about 5 minutes end to end.
- `--effort <level>` raises reasoning for logic-heavy units; leave it at the default for
  mechanical ones. M3 can run with thinking on or off; thinking on suits multi-step logic.
- `--output-schema <file>` can force the final report into JSON if you parse it by script.
- `--append-system-prompt-file` is a good place for the standing rules (the "Forbidden" and
  "Known pitfalls" sections) so each work order stays short.
- M3 has a 1M-token context. Do not use it as a reason to paste the repository; focused
  context still produces better code.

## Claude Code (`claude -p`) as a worker (Sonnet or Haiku)

```bash
claude -p --model sonnet --permission-mode acceptEdits \
  --allowedTools "Read,Edit,Write,Bash(pytest:*)" \
  --output-format text < "$OUT/wo-12.md" > "$OUT/wo-12.txt"
```

Inside a Claude Code session, a subagent (Agent tool with `model: sonnet` or `haiku`) is the
simpler route; give it the work order as its prompt.

## Codex (`codex exec`)

```bash
codex exec --cd "$REPO" --sandbox workspace-write -m <model> - < "$OUT/wo-12.md" > "$OUT/wo-12.txt"
```

## Grok, OpenCode, Aider, others

Any agent that accepts a prompt non-interactively and can edit files and run a command works.
For Aider, `--message-file wo-12.md --file <allowed files> --read <context files> --yes-always`
keeps it to the allowed files by construction. For a plain chat model with no tools, ask for
the full new contents of each allowed file, write them yourself, then run the gate.

## Orchestration runtimes

When the coordinator runs inside a runtime with its own delegation tool (Claude Code
subagents, T3 Code `delegate_task`, Hermes/OpenClaw sessions), use that tool instead of a
shell job, pass the work order as the task, and follow the runtime's rules for waiting:
do not poll in a sleep loop if completion wakes you.
