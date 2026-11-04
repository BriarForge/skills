#!/usr/bin/env bash
# Push the local private-terms list to the PUBLIC_SAFE_TERMS repository secret,
# so the public-safe GitHub Action checks the same words as the local hook.
# Run this after every edit to the terms file. The terms never enter the repo.
set -euo pipefail
terms="${PUBLIC_SAFE_TERMS_FILE:-$HOME/.config/briarforge/private-terms.txt}"
[ -f "$terms" ] || { echo "No terms file at $terms" >&2; exit 2; }
grep -v '^\s*#' "$terms" | grep -v '^\s*$' | gh secret set PUBLIC_SAFE_TERMS -R BriarForge/skills
echo "PUBLIC_SAFE_TERMS updated from $terms ($(grep -cv '^\s*#\|^\s*$' "$terms") terms)."
