---
name: version-assignment
description: Assign the next x.y.z Semantic Version before cutting a release by auditing both git commit history and actual repository diffs (major changes uprev x, minor changes uprev y, bug fixes uprev z). Handles pre-1.0 (0.y.z) stability guards, silent breaking-change detection, non-conventional histories, tag collision checks, monorepos, and version-file alignment. Use before any release bump, tag creation, or changelog finalization.
version: 1.0.0
author: McoreD
license: MIT

metadata:
  hermes:
    tags: [versioning, semver, release, git, changelog, automation, standards]
    related_skills: [conventional-commits, grow-together, new-repo-onboarding]

required_commands:
  - git
  - python3
---

# version-assignment

Determine the right `x.y.z` version number before cutting a release, grounded in
both commit history **and** the actual repository diff.

Commit prefixes alone miss silent breaking changes (removed CLI flags, renamed
config keys, schema changes, bumped runtime minimums) and over-bump internal
`feat:` commits that never affect shipped behavior. This skill combines
[Semantic Versioning 2.0.0](https://semver.org/) with a two-signal audit
(commits + code diff) so every release version is defensible, consistent, and
reproducible.

## Core `x.y.z` Rules

| Bump | Version change | When to uprev |
| --- | --- | --- |
| **Major (`x`)** | `x.y.z` -> `(x+1).0.0` | Incompatible public API, CLI, config, file-format, database, or protocol change; removed/renamed user-facing capability; dropped platform/OS/runtime support that breaks existing users; or deliberate `0.y.z` -> `1.0.0` graduation. |
| **Minor (`y`)** | `x.y.z` -> `x.(y+1).0` | Backward-compatible new user-facing feature, new CLI command/flag, new public API or option, notable UX enhancement, or public API deprecation. |
| **Patch (`z`)** | `x.y.z` -> `x.y.(z+1)` | Backward-compatible bug fix, crash/regression fix, security patch, performance improvement without new public surface, shipped packaging/installer fix, or CI retry after a failed unshipped tag. |
| **None** | Stay at `x.y.z` | Only non-shipped files changed (internal tests, CI workflows, contributor docs, formatting). Do not cut a release unless a packaging/docs release is explicitly intended (then `z`). |

### Pre-1.0 Rule (`0.y.z`)

Per SemVer 2.0.0 Clause 4, `0.y.z` is initial development and the public API is
not yet frozen:

- **Default (safe pre-1.0 policy):** While `x == 0`, breaking changes and new
  features uprev **`y`** (`0.(y+1).0`) and bug fixes uprev **`z`**
  (`0.y.(z+1)`). Never silently jump `0.y.z` -> `1.0.0` from a single `!` commit.
- **Graduating to `1.0.0`:** Reaching `1.0.0` signals API/product stability and
  requires an explicit maintainer decision. If a breaking change appears on
  `0.y.z`, flag it prominently in the Version Assignment Report and ask whether
  the maintainer wants `0.(y+1).0` (default) or a `1.0.0` launch.
- **Strict `x.y.z` override:** If a repository explicitly opts into bumping `x`
  on major pre-1.0 changes, pass `--pre1-policy major` to the helper script and
  note the repo policy in the report.

## Workflow (Run Before Cutting Any Release)

### Step 1: Identify the Base Release Tag and Range

1. Fetch tags so local and remote history agree (`git fetch --tags`).
2. Find the latest reachable release tag on the release branch (`git tag --merged HEAD --sort=-v:refname`).
3. Match the repository's existing tag style:
   - Standard tag prefix (`v1.2.3` vs `1.2.3`).
   - Monorepo package tags (`<pkg>-v1.2.3` or `<pkg>@1.2.3`).
   - Fork tags carrying SemVer build metadata (for example `v0.1.2+fork.1`): keep
     upstream tags separate from fork tags; check `PATCHES.md` or release history
     before picking a base tag.
4. If no prior release tag exists, default the initial release to `0.1.0` (or
   `1.0.0` only if the maintainer explicitly declares the first release stable).

### Step 2: Run the Helper Analyzer

Run the bundled zero-dependency analyzer from the target repository (resolving
the script relative to this skill directory):

```bash
python3 <skill-dir>/scripts/assign-version.py --repo .
```

Useful flags:
- `--from-tag <tag>`: override auto-detected base tag (for monorepos or fork branches).
- `--prefix <prefix>`: filter tags by prefix (default auto-detects `v` or bare `x.y.z`).
- `--pre1-policy {minor,major}`: choose how breaking changes behave on `0.y.z` (default `minor`).
- `--check-files`: report version-bearing files found in the repository and whether they match the base version.
- `--json`: emit machine-readable JSON for release pipelines.

The script inspects `git log --no-merges <base>..HEAD` and
`git diff --name-status <base>..HEAD` to report:
- Current base tag and parsed `x.y.z`
- Conventional Commit signals (`!`, `BREAKING CHANGE:` / `BREAKING-CHANGE:`, `feat`, `fix`, `perf`, `revert`, other)
- Non-conventional commits that need manual classification
- High-risk diff paths (public APIs, schemas, migrations, CLI definitions, packaging/installers, manifests)
- Whether the diff appears non-shipping (docs/tests/CI only)
- Candidate next `x.y.z` and any tag collision check

### Step 3: Audit the Actual Diff (Catch Commit-vs-Code Drift)

Never accept commit prefixes blindly. Inspect `git diff --stat <base>..HEAD`
and review every commit that touches shipped code or public contracts:

1. **Hunt for silent Major (`x`) changes:**
   - Removed, renamed, or signature-changed public exports, traits, endpoints, RPCs, or hooks.
   - Removed or renamed CLI commands, flags, exit codes, or environment variables.
   - Incompatible config, settings, database schema, or saved-file format changes without automatic migration.
   - Raised minimum OS, language runtime, or required dependency version that breaks existing environments.
   - Replaced installer/packaging format or installation path that alters upgrade behavior.
   - For libraries, run available automated API checkers (for example `cargo semver-checks` for Rust crates or public API diff tools for TypeScript/C#).
2. **Hunt for silent Minor (`y`) changes:**
   - User-visible features, UI workflows, settings, or subcommands landed under `chore:`, `refactor:`, or non-conventional subjects.
   - Newly deprecated public APIs (SemVer 2.0.0 Rule 7 requires a `minor` bump on deprecation).
3. **Downgrade inflated `feat:` commits when warranted:**
   - If a commit titled `feat:` only added developer scripts, internal test harnesses, or CI tooling with zero shipped behavior change, do not let it inflate a bug-fix release from `z` to `y`. Record why in the report.
4. **Evaluate reverts carefully:**
   - Reverting an unreleased commit inside `<base>..HEAD` cancels its impact.
   - Reverting a feature that shipped in a previous release is usually a **Major** breaking change (removal of existing public functionality).

### Step 4: Guard Against Tag Collisions and Failed Releases

Before confirming the version:

```bash
git tag -l "<tag>"
git ls-remote --tags origin "refs/tags/<tag>"
```

- **Never reuse or move an existing release tag.** If `vX.Y.Z` was already tagged
  and failed during CI before publishing, uprev `z` to `vX.Y.(Z+1)` and note the
  skipped tag.
- **Check version monotonicity:** the assigned `x.y.z` must be strictly greater
  than the latest published release on the same release line.

### Step 5: Emit the Version Assignment Report

Before editing any version file or creating a tag, produce a concise report so a
maintainer or release reviewer can verify the call in seconds:

```markdown
## Version Assignment: `v1.4.0` (Minor — uprevs `y`)

- **Base tag:** `v1.3.2` (`<base-sha>`) -> `HEAD` (`<head-sha>`, 14 commits)
- **Bump driver:** `MINOR (y)` — 2 new user-facing features, 5 bug fixes, 0 breaking changes
- **Pre-1.0 rule:** Not applicable (`x >= 1`)
- **Commit-vs-diff check:** Verified public API, CLI flags, config schema, and packaging; no silent breaking changes found. Downgraded 1 CI-only `feat(ci):` commit to non-shipping.
- **Tag collision check:** `v1.4.0` does not exist locally or on `origin`.

### Evidence
- **Major (`x`):** None
- **Minor (`y`):**
  - `a1b2c3d` `feat(export): add WebP output option`
  - `e4f5a6b` `feat(cli): add --format json flag`
- **Patch (`z`):**
  - `c7d8e9f` `fix(tray): prevent duplicate menu items after theme change` (plus 4 other fixes)
- **Non-shipping:** 7 commits (`docs`, `test`, `ci`)

### Version files to update before tagging
- `Cargo.toml` (`1.3.2` -> `1.4.0`)
- `Cargo.lock` (sync workspace package version)
- `CHANGELOG.md` (add `## [1.4.0]` section)
```

### Step 6: Sync Every Version File Before Tagging

Update all version-bearing files in the repository so they match the assigned
`x.y.z` cleanly (run `--check-files` to catch ones easy to forget):

- Rust: `Cargo.toml` (`[workspace.package]` or crate manifests) and `Cargo.lock`
- JavaScript / TypeScript: `package.json` (and lockfile / workspace manifests)
- Python: `pyproject.toml`, `setup.cfg`, `__init__.py` (`__version__`)
- C / C++ / Linux packaging: `CMakeLists.txt`, `PKGBUILD`, `.spec`, `debian/changelog`
- .NET / C#: `Directory.Build.props`, `*.csproj` (`<Version>`)
- Blood: `package.blood` / `workspace.blood`
- Installers & app metadata: `.iss`, `Info.plist`, `.desktop`, `metainfo.xml`, `version` / `VERSION` files
- Release notes: `CHANGELOG.md`

Hand off to the repository's release procedure (or `publish-release` skill) once
version files, lockfiles, and changelog are updated and all release checks pass.

## Edge Cases Quick Reference

| Scenario | Recommended `x.y.z` action |
| --- | --- |
| First release, no tags yet | `0.1.0` (initial development) or `1.0.0` (only if explicitly stable). |
| Breaking change on `0.8.0` | `0.9.0` by default (flag breaking change; bump to `1.0.0` only with explicit maintainer sign-off). |
| Breaking change on `1.2.3` | `2.0.0` (reset `y` and `z` to `0`). |
| Features + bug fixes on `1.2.3` | `1.3.0` (`y` wins over `z`; reset `z` to `0`). |
| Security or dependency fix only | `z` (`1.2.4`), unless the dependency upgrade forces breaking API/minimum-runtime changes (`x`, or `y` on `0.y.z`). |
| Only docs / tests / CI changed | Flag as `none`; do not release unless intentionally shipping a packaging/docs update (`z`). |
| Failed tag `v1.2.4` on CI outage | Never reuse `v1.2.4`; assign `v1.2.5`. |
| Monorepo with independent packages | Scope `--from-tag` and diff inspection to the package's path and tag prefix (`<pkg>-vX.Y.Z`). |
| Pre-release / release candidate | Append `-rc.1` / `-beta.1` to the **already-bumped** target version (for example `1.4.0-rc.1`, not `1.3.2-rc.1`). |
