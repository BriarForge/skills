# BriarForge skills

Public agent skills in the `SKILL.md` format, usable by Claude Code, Codex and other
agents that load skills from a folder.

| Skill | What it does |
|---|---|
| [`dev-grill-spec-driven`](dev-grill-spec-driven/SKILL.md) | Grill the user until every design decision is settled, then build the feature through spec-driven development (requirements, plan, validation, implement, merge). |
| [`research-dogfood`](research-dogfood/SKILL.md) | Exploratory QA of a web app: plan, explore, collect evidence, write a bug report. |
| [`scaffold-delegate`](scaffold-delegate/SKILL.md) | A frontier coordinator scaffolds compiling stubs and frozen tests; weaker coding agents (MiniMax M3, Sonnet, Haiku, ...) fill in bodies; a mechanical gate and diff review accept or escalate each unit. |
| [`pr-visual-evidence`](pr-visual-evidence/SKILL.md) | Open a PR or issue a maintainer understands at a glance: reproduce, capture cropped and redacted before/after screenshots (or an event log for timing bugs), host them on a fork's assets branch with commit-pinned links, and write the description around them. |
| [`research-security-audit`](research-security-audit/SKILL.md) | Source-grounded security audit of a codebase, with validated findings and a coverage ledger. |

## Install

Link a skill into your agent's skill folder, for example:

```bash
git clone https://github.com/BriarForge/skills.git
ln -s "$PWD/skills/dev-grill-spec-driven" ~/.claude/skills/dev-grill-spec-driven
ln -s "$PWD/skills/dev-grill-spec-driven" ~/.codex/skills/dev-grill-spec-driven
```

## Credits

- `dev-grill-spec-driven` combines [Matt Pocock's skills](https://github.com/mattpocock/skills) (MIT) and the DeepLearning.AI + JetBrains
  [Spec-Driven Development with Coding Agents](https://learn.deeplearning.ai/courses/spec-driven-development-with-coding-agents/information) course. See its `references/sources.md`.
- `research-dogfood` is adapted from [Hermes Agent](https://github.com/NousResearch/hermes-agent) (MIT).
- `research-security-audit` is adapted from Cloudflare's security audit skill (MIT, see its `LICENSE`).

## License

MIT, see [LICENSE](LICENSE). Skills adapted from other projects keep their original notices.

## Contributing

This repo is public. Read [AGENTS.md](AGENTS.md) first, enable the safety hook with
`git config core.hooksPath .githooks`, and never commit with `--no-verify`.
