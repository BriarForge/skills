# BriarForge skills

Public agent skills in the `SKILL.md` format, usable by Claude Code, Codex and other
agents that load skills from a folder.

| Skill | What it does |
|---|---|
| [`desktop-native-ui`](desktop-native-ui/SKILL.md) | Build calm, uncluttered, native-quality desktop apps across Avalonia UI, Rust (GPUI or Tauri), SwiftUI, and cross-platform toolkits, with semantic tokens, keyboard-first interaction, and a pre-delivery review checklist. |
| [`desktop-ui-check`](desktop-ui-check/SKILL.md) | Check a desktop app's window like a careful human tester: isolated screen and throwaway data, every control by mouse and keyboard, failure states, screenshots, and a Pass or Fail report that says what could not be checked. |
| [`dev-grill-spec-driven`](dev-grill-spec-driven/SKILL.md) | Grill the user until every design decision is settled, then build the feature through spec-driven development (requirements, plan, validation, implement, merge). |
| [`grow-together`](grow-together/SKILL.md) | Build on a fast-moving upstream through your own small patched fork: patch it, pin your product to the commit, keep up with releases, offer patches back upstream, and drop them once upstream has them. |
| [`new-repo-onboarding`](new-repo-onboarding/SKILL.md) | Onboard agents into a new or newly forked repository: protect the default branch against deletion and force-pushes on GitHub, link unchanging shared skills globally, scaffold a lean `AGENTS.md`, and create tailored repo-local skills (`changelog`, `publish-release`, and related workflows) inside `.agents/skills/`. |
| [`research-dogfood`](research-dogfood/SKILL.md) | Exploratory QA of a web app: plan, explore, collect evidence, write a bug report. |
| [`scaffold-delegate`](scaffold-delegate/SKILL.md) | A frontier coordinator scaffolds compiling stubs and frozen tests; weaker coding agents (MiniMax M3, Sonnet, Haiku, ...) fill in bodies; a mechanical gate and diff review accept or escalate each unit. |
| [`pr-visual-evidence`](pr-visual-evidence/SKILL.md) | Open a PR or issue a maintainer understands at a glance: reproduce, capture cropped and redacted before/after screenshots (or an event log for timing bugs), attach them with `gh --attach`, and write the description around them. |
| [`blood-animations`](blood-animations/SKILL.md) | Master animation and visual effects in Blood (anomalyco/blood): springs, easing, canvas Drift, particles, fluids, shaders, kinetic text, games and film-from-code, distilled from bloodshot, bloom, blood-bath, dapple, leech and other repos shared on X and GitHub. |
| [`continuous-codebase-audit`](continuous-codebase-audit/SKILL.md) | Read every code file, fix and commit each broken, inconsistent, inefficient or unneeded thing, then start another audit pass and keep going until stopped. No sub-agents. |
| [`research-security-audit`](research-security-audit/SKILL.md) | Source-grounded security audit of a codebase, with validated findings and a coverage ledger. |
| [`design-principles`](design-principles/SKILL.md) | Distill a project's recurring yes/no decisions from git history into 5-7 durable, evidence-backed design principles so agents answer "which one would you pick?" consistently. |
| [`project-goals`](project-goals/SKILL.md) | Define one measurable north-star number for the project and one metric per subsystem, with exact measurement methods and baselines, so agents answer "is this good enough?" and iterate. |
| [`empirical-research`](empirical-research/SKILL.md) | Evaluate new asks against design principles and project goals, validate assumptions with a tiny empirical spike, feed findings back into those files, and calibrate autonomy with 5-decision blind holdout evals. |
| [`version-assignment`](version-assignment/SKILL.md) | Assign the next `x.y.z` Semantic Version before cutting a release by auditing both commit history and repository diffs (`x` major, `y` minor, `z` patch), with pre-1.0 guards, silent breaking-change checks, tag collision checks, and version-file alignment. |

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
- `design-principles`, `project-goals`, and `empirical-research` are inspired by [@poteto's three elemental agent skills](https://x.com/poteto) and [@Voxyz_ai's 3-page guide](https://x.com/Voxyz_ai).

## License

MIT, see [LICENSE](LICENSE). Skills adapted from other projects keep their original notices.

## Contributing

This repo is public. Read [AGENTS.md](AGENTS.md) first, enable the safety hook with
`git config core.hooksPath .githooks`, and never commit with `--no-verify`.
