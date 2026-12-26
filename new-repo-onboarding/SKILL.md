---
name: new-repo-onboarding
description: Onboard coding agents into a new or about-to-be-created repository. Links unchanging shared skills globally (such as grow-together, conventional-commits, and desktop-ui-check) without copying them, scaffolds a lean AGENTS.md, and instructs the agent to generate tailored repo-specific local skills inside <repo>/.agents/skills/ (such as changelog and publish-release) matched to the repository's actual language, version files, CI, and release targets. Use when starting a new repository, adopting a fork, or auditing an existing repository's agent onboarding setup.
version: 1.0.0
author: McoreD
license: MIT

metadata:
  hermes:
    tags: [onboarding, repository, skills, agents-md, changelog, publish-release, grow-together, scaffolding]
    related_skills: [grow-together, desktop-ui-check, pr-visual-evidence]
---

# new-repo-onboarding

Set up a new, about-to-be-created, or newly forked repository so every coding agent
working in it follows the same session-start habits, build gates, and release rules.

**Core rule: link what stays the same, generate what is unique to the repo.**

- **Shared skills that do not vary by repository** live once in a shared skills folder
  (for example `~/.agents/skills/`) and are **linked or referenced**, never copied into
  every repository where they will drift.
- **Repo-specific workflows** (`changelog`, `publish-release`, and any repo-tailored
  `commit` or `deploy` flow) are **authored fresh inside `<repo>/.agents/skills/`** so
  their commands, version files, artifact names, and CI checks match this repository
  exactly.

## Step 1: Gather repository context

Inspect the repository first (or ask 3-4 brief questions if it is empty or not created
yet):

1. **Stack and toolchain:** language, package/build manager, test and lint commands
   (for example Cargo, Blood, Bun/Node, .NET, CMake, Go, Python).
2. **Origin and fork status:** standalone repository or fork of an upstream repository
   (if a fork, capture the upstream URL, tracked branch, and whether upstream tags must
   stay separate from fork tags).
3. **Visibility and git policy:** public or private; commit convention (such as
   Conventional Commits 1.0.0); author/committer identity and trailer rules; secret-scan
   or public-safety hooks; license.
4. **Ship target and CI:** desktop app, CLI binary, library, web service, or library-only;
   supported OS/architectures; existing `.github/workflows/` or packaging scripts.

## Step 2: Link unchanging global skills (never copy)

Check the host's shared skills directory (such as `~/.agents/skills/`, `~/.claude/skills/`,
or `~/.codex/skills/`). Only include skills that genuinely fit this repository, and
verify each link resolves (`test -f <link>/SKILL.md`) before referencing it:

| Shared skill | When to link and reference |
| --- | --- |
| `grow-together` | **Always** for session-start pulls; mandatory whenever the repo is a fork or pins a forked dependency. |
| `conventional-commits` | When the repository uses Conventional Commits 1.0.0 and SemVer release bumps. |
| `desktop-native-ui` / `desktop-ui-check` | Only when the repository builds a native desktop GUI. |
| `pr-visual-evidence` | When UI changes are reviewed through pull requests. |
| Stack skills (for example `blood`, `nsh`, `rust`) | Only when matching toolchain files exist in the repository. |

- If a needed shared skill exists in a local shared skills clone (for example
  `~/Work/BriarForge/skills/<name>`), create a symlink in `~/.agents/skills/<name>`
  rather than copying its files into the target repository.
- Never copy global skill bodies into `<repo>/.agents/skills/` or paste them wholesale
  into `AGENTS.md`. Reference them by name and path instead.

## Step 3: Create repo-specific local skills in `<repo>/.agents/skills/`

Create `<repo>/.agents/skills/` (and symlink `.claude/skills -> .agents/skills` if the
repo uses Claude Code discovery) and author **tailored, up-to-date skills** grounded in
this repository's actual files and workflows. Never copy another repository's `changelog`
or `publish-release` skill unchanged.

### 3.1 `<repo>/.agents/skills/changelog/SKILL.md`

Create a repo-specific `changelog` skill covering:
- **Exact file and heading format:** root `CHANGELOG.md` (or fork changelog path),
  matching release heading pattern, release URL (`https://github.com/<owner>/<repo>/releases/tag/v<version>`),
  and any anchor or parser format expected by release tooling.
- **Voice and grouping:** plain-English summary for real users, grouped under clear
  headings (`Highlights`, `Added`, `Changed`, `Fixed`, `Known limits`) with no raw
  commit-hash dumps.
- **Verification steps:** inspect `git log <prev-tag>..HEAD --oneline`, verify every
  claimed feature or platform note against the actual codebase, and keep unreleased vs
  shipped state honest.

### 3.2 `<repo>/.agents/skills/publish-release/SKILL.md`

Create a repo-specific `publish-release` skill covering:
- **Explicit authorization gate:** state clearly that local builds, packaging, or staging
  runs never authorize bumping versions, pushing tags, or publishing a release without
  an explicit maintainer request.
- **Pre-flight checks:** clean tree on the release branch, fast-forward pull, fetch tags,
  and verify `vX.Y.Z` does not already exist locally or on `origin` (never reuse a tag).
- **Exact version locations in this repo:** enumerate every file that stores the version
  (manifests, lockfiles, resource files, installer scripts, workflow defaults) by exact
  relative path.
- **Changelog update:** require running `<repo>/.agents/skills/changelog/SKILL.md` before
  tagging, and document how the release description embeds that section.
- **Build, lint, test, and smoke-test gate:** list the exact commands for each shipped
  OS/architecture and enforce the tested-platform rule (ship only platforms actually
  built and smoke-tested, or mark untested targets explicitly).
- **Packaging, checksums, tagging, and CI monitoring:** exact artifact naming pattern,
  SHA-256 checksums, tag push, CI watch, and post-release verification.
- **Early-repo honesty:** if CI or installers are not wired yet, mark those lines
  explicitly with `TODO` instead of inventing nonexistent scripts or workflows.

### 3.3 Optional repo-specific skills (add only when needed)

Add extra local skills under `<repo>/.agents/skills/` only when the repo has a real
recurring workflow that differs from global defaults:
- `commit` when the repo has custom commit wrappers, co-author rules, or secret-scan
  hooks.
- `deploy` when the repo deploys to a specific hosting target (Workers, VPS, container,
  store).
- `sync-upstream` when a fork has non-trivial upstream rebase/merge or conflict-handling
  steps beyond `grow-together`.

## Step 4: Scaffold or update root `AGENTS.md` (and `PATCHES.md` for forks)

Write or update a concise root `AGENTS.md` (aim for under 8 KiB) containing:
- **Purpose and architecture:** 2-4 lines on what the repo builds and where key code lives.
- **Session start:** reference `grow-together` and the exact branch/remote pull rule.
- **Verification gate:** the exact lint, typecheck, test, and build commands required
  before finishing work.
- **Git, privacy, and release rules:** commit style, author/identity policy, secret-safety
  boundaries (for public repos, forbid personal paths, hostnames, private repo URLs, or
  internal names), and explicit release authorization rule.
- **Skills map:** a short table listing:
  - **Global linked skills** (for example `grow-together`, `conventional-commits`)
  - **Repo-local skills** (`<repo>/.agents/skills/changelog`,
    `<repo>/.agents/skills/publish-release`, and any optional ones created)
- **For forks:** add `PATCHES.md` recording the pinned upstream base commit/tag, each
  fork patch (one fix per commit, marked with `FORK PATCH` in upstream files), and its
  upstream PR/issue status. Ensure the `upstream` remote is configured locally.

## Step 5: Audit mode (re-running on an existing repository)

When invoked on a repository that already has `AGENTS.md` or `.agents/skills/`:
1. Preserve all existing project invariants and custom rules.
2. Check every referenced global skill link and fix broken symlinks.
3. Compare `.agents/skills/changelog/SKILL.md` and
   `.agents/skills/publish-release/SKILL.md` against current manifests, version files,
   and `.github/workflows/`; update stale paths, commands, or artifact names.
4. Remove copied copies of unchanging global skills only after confirming the global link
   is present and referenced in `AGENTS.md`.

## Step 6: Verify before reporting done

Run these checks before finishing onboarding:
1. Every linked global skill resolves to a readable `SKILL.md`.
2. Every repo-local file in `.agents/skills/*/SKILL.md` has valid YAML frontmatter
   (`name` matching its folder name and a clear `description`).
3. Every file path and command named in `AGENTS.md` and `.agents/skills/*/SKILL.md`
   exists in the repo (or is explicitly marked `TODO` for an unbuilt step).
4. For public repositories, run the repo's secret/public-safety check (or grep for local
   home paths, tokens, and private names) and confirm zero hits.
5. Report back with a short table showing **Global linked skills**, **Repo-local skills
   created/updated**, and any remaining `TODO` items.
