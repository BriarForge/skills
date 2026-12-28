---
name: new-repo-onboarding
description: Onboard coding agents into a new or about-to-be-created repository. Automatically protects the default branch on GitHub against deletion and force-pushes, links unchanging shared skills globally (such as grow-together, conventional-commits, and desktop-ui-check) without copying them, scaffolds a lean AGENTS.md, and instructs the agent to generate tailored repo-specific local skills inside <repo>/.agents/skills/ (such as changelog and publish-release) matched to the repository's actual language, version files, CI, and release targets. Use when starting a new repository, adopting a fork, or auditing an existing repository's agent onboarding setup.
version: 1.1.0
author: McoreD
license: MIT

metadata:
  hermes:
    tags: [onboarding, repository, branch-protection, skills, agents-md, changelog, publish-release, grow-together, scaffolding]
    related_skills: [grow-together, desktop-ui-check, pr-visual-evidence]
---

# new-repo-onboarding

Set up a new, about-to-be-created, or newly forked repository so every coding agent
working in it follows the same branch-safety, session-start, build-gate, and release
rules.

**Core rule: protect the default branch, link what stays the same, generate what is unique to the repo.**

- **Default-branch protection on GitHub** is enabled automatically so neither admins
  nor agents can delete or force-push the default branch by mistake.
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
3. **Visibility and git policy:** public or private; default branch name; commit
   convention (such as Conventional Commits 1.0.0); author/committer identity and
   trailer rules; secret-scan or public-safety hooks; license.
4. **Ship target and CI:** desktop app, CLI binary, library, web service, or library-only;
   supported OS/architectures; existing `.github/workflows/` or packaging scripts.

## Step 2: Protect the default branch on GitHub

Whenever the repository is hosted on GitHub and you have admin access, automatically
protect its default branch against deletion and force-pushes before handing the repo
over for development:

1. **Check existing branch rules first:**
   ```bash
   gh api repos/<owner>/<repo>/rules/branches/<default-branch>
   ```
   Follow the repository's GitHub identity rules when running `gh` (for example clearing
   custom `GH_CONFIG_DIR` overrides when the repo requires the owner's account).

2. **Create an active repository ruleset** if both `deletion` and `non_fast_forward`
   are not already enforced on `<default-branch>`:
   ```bash
   gh api -X POST repos/<owner>/<repo>/rulesets --input - <<'EOF'
   {
     "name": "Protect default branch",
     "target": "branch",
     "enforcement": "active",
     "bypass_actors": [],
     "conditions": {
       "ref_name": {
         "include": ["~DEFAULT_BRANCH"],
         "exclude": []
       }
     },
     "rules": [
       {"type": "deletion"},
       {"type": "non_fast_forward"}
     ]
   }
   EOF
   ```
   - Targeting `~DEFAULT_BRANCH` protects `main` (or whichever branch is default) even
     if the default branch is later renamed.
   - Setting `bypass_actors: []` ensures nobody (including admins or automated scripts)
     can accidentally delete or force-push the default branch, while normal
     fast-forward pushes and PR merges continue to work without friction.
   - Only add stricter rules (required PR reviews, required status checks, linear
     history) if the maintainer explicitly asks for them.

3. **Verify immediately:** re-run
   `gh api repos/<owner>/<repo>/rules/branches/<default-branch>` and confirm both
   `deletion` and `non_fast_forward` appear in the response.

4. **Plan or permission limits:** if the repository is a private repo on a GitHub plan
   that rejects rulesets (`HTTP 403` / upgrade required), try classic branch protection
   with `allow_force_pushes: false` and `allow_deletions: false`; if that is also
   blocked by plan or permissions, record the exact limitation in the onboarding report
   instead of failing silently.

## Step 3: Link unchanging global skills (never copy)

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

## Step 4: Create repo-specific local skills in `<repo>/.agents/skills/`

Create `<repo>/.agents/skills/` (and symlink `.claude/skills -> .agents/skills` if the
repo uses Claude Code discovery) and author **tailored, up-to-date skills** grounded in
this repository's actual files and workflows. Never copy another repository's `changelog`
or `publish-release` skill unchanged.

### 4.1 `<repo>/.agents/skills/changelog/SKILL.md`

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

### 4.2 `<repo>/.agents/skills/publish-release/SKILL.md`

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

### 4.3 Optional repo-specific skills (add only when needed)

Add extra local skills under `<repo>/.agents/skills/` only when the repo has a real
recurring workflow that differs from global defaults:
- `commit` when the repo has custom commit wrappers, co-author rules, or secret-scan
  hooks.
- `deploy` when the repo deploys to a specific hosting target (Workers, VPS, container,
  store).
- `sync-upstream` when a fork has non-trivial upstream rebase/merge or conflict-handling
  steps beyond `grow-together`.

## Step 5: Scaffold or update root `AGENTS.md` (and `PATCHES.md` for forks)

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

## Step 6: Audit mode (re-running on an existing repository)

When invoked on a repository that already has `AGENTS.md` or `.agents/skills/`:
1. Preserve all existing project invariants and custom rules.
2. Check GitHub default-branch rules (`gh api repos/<owner>/<repo>/rules/branches/<default-branch>`)
   and add the `deletion` + `non_fast_forward` ruleset from Step 2 if missing.
3. Check every referenced global skill link and fix broken symlinks.
4. Compare `.agents/skills/changelog/SKILL.md` and
   `.agents/skills/publish-release/SKILL.md` against current manifests, version files,
   and `.github/workflows/`; update stale paths, commands, or artifact names.
5. Remove copied copies of unchanging global skills only after confirming the global link
   is present and referenced in `AGENTS.md`.

## Step 7: Verify before reporting done

Run these checks before finishing onboarding:
1. Default-branch protection on GitHub enforces both `deletion` and `non_fast_forward`
   (or the exact plan/permission limit is noted in the report).
2. Every linked global skill resolves to a readable `SKILL.md`.
3. Every repo-local file in `.agents/skills/*/SKILL.md` has valid YAML frontmatter
   (`name` matching its folder name and a clear `description`).
4. Every file path and command named in `AGENTS.md` and `.agents/skills/*/SKILL.md`
   exists in the repo (or is explicitly marked `TODO` for an unbuilt step).
5. For public repositories, run the repo's secret/public-safety check (or grep for local
   home paths, tokens, and private names) and confirm zero hits.
6. Report back with a short table showing **Default-branch protection**, **Global linked
   skills**, **Repo-local skills created/updated**, and any remaining `TODO` items.
