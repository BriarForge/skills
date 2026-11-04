# AGENTS.md — BriarForge/skills (public)

This repository is **public**. Everything committed here, including history, can be
read, cached and indexed by anyone. Treat every commit as a publication.

## What belongs here

Only skills that are useful to anyone and say nothing about a particular person,
household, machine or private system. A skill qualifies only if it can be
published **unchanged** from its source, or is written for this repo from the start.

## Never commit

- Credentials of any kind: API keys, tokens, passwords, private keys, OAuth files,
  `.env` files, cookies, session dumps.
- Personal information: real names of private people, family details, home or
  work addresses, phone numbers, personal email addresses, account or policy
  numbers, tax or health details, financial figures.
- Host details: absolute paths into a real home directory (`/home/<name>/`,
  `/Users/<name>/`), hostnames, private IPs, Tailscale names, ports of private
  services.
- Private-system details: Discord/Slack channel or role IDs, bot names tied to a
  private org, private repository names or URLs, internal domains, cron targets.
- References that only resolve in a private repo (for example a `related_skills`
  entry naming a private skill).

Use placeholders instead: `~/`, `$HOME`, `<repo>`, `user@example.com`,
`https://example.com`. For a deliberate placeholder that still looks like a secret
(for example a fake token in a "how to spot leaks" section), add the comment
`public-safe: allow` on that line.

## Enforcement (run it, don't bypass it)

`scripts/check-public-safe.py` scans for secrets, personal paths, real emails, IDs,
phone numbers, private IPs, and a list of private terms. The private-terms list is
**not** in this repo. It is read from `~/.config/briarforge/private-terms.txt`
locally and from the `PUBLIC_SAFE_TERMS` repository secret in CI. Never copy those
terms into any file here, including this one.
After changing the local list, run `scripts/sync-private-terms.sh` to update the
CI secret.

1. Enable the hook once per clone:
   ```bash
   git config core.hooksPath .githooks
   ```
2. Before committing, run `python3 scripts/check-public-safe.py --all`.
3. Do **not** use `git commit --no-verify` or edit the scanner to silence a finding.
   Remove the content instead. If the scanner is wrong, fix the pattern in its own
   commit and explain why.
4. The `public-safe` GitHub Action runs the same scan on every push and pull request.

## If something sensitive was pushed

Deleting it in a new commit is not enough: it stays in history. Stop, tell the
repository owner, rotate any exposed credential immediately, and let the owner
decide on rewriting history.

## Adding a skill

- Folder = skill name, with `SKILL.md` at its root (`name`, `description`,
  `version`, `author`, `license` in the frontmatter).
- Credit the upstream project and keep its licence notice when adapting someone
  else's skill.
- Add a row to the table in `README.md`.
- Copy files in fresh; never merge or cherry-pick from a private repository's history.
