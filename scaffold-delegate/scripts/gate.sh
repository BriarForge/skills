#!/usr/bin/env bash
# gate.sh - mechanical acceptance gate for a delegated work order.
#
#   gate.sh snapshot
#       Print a git tree id for the current working tree, including untracked
#       (not ignored) files. Does not commit and does not touch the real index.
#
#   gate.sh check --base <tree-or-commit> [options]
#       --allow <glob>     path the worker may change (repeatable; required)
#       --lock <glob>      path that must not change, even if allowed (repeatable)
#       --marker <text>    stub marker that must be gone from allowed files (default WORKER-TODO)
#       --forbid <regex>   extended regex that must not appear in added lines (repeatable)
#       --no-default-forbid  drop the built-in forbid list
#       --run <command>    command that must exit 0, run from the repo root (repeatable)
#       --ignore <glob>    generated path to skip in the scope check (repeatable; added to
#                          built-in caches such as __pycache__, .pytest_cache, node_modules)
#
# Globs use bash pattern matching against repo-relative paths; '*' also matches '/',
# so 'tests/*' covers the whole tests tree.
# Run from anywhere inside the repository. Exit 0 = pass, 1 = fail, 2 = usage error.
set -uo pipefail

die() { echo "gate: $*" >&2; exit 2; }

root=$(git rev-parse --show-toplevel 2>/dev/null) || die "not inside a git repository"
cd "$root" || die "cannot cd to $root"

snapshot() {
  local idx
  idx=$(mktemp) || die "mktemp failed"
  local gitidx
  gitidx=$(git rev-parse --git-path index)
  [[ -f $gitidx ]] && cp "$gitidx" "$idx" || rm -f "$idx"
  GIT_INDEX_FILE=$idx git add -A . >/dev/null 2>&1 || { rm -f "$idx"; die "git add failed"; }
  GIT_INDEX_FILE=$idx git write-tree
  rm -f "$idx"
}

matches() { # path, globs...
  local p=$1 g; shift
  for g in "$@"; do [[ $p == $g ]] && return 0; done
  return 1
}

cmd=${1:-}; shift || true
case $cmd in
  snapshot) snapshot; exit $? ;;
  check) ;;
  *) sed -n '2,20p' "$0" | sed 's/^# \{0,1\}//'; exit 2 ;;
esac

base="" marker="WORKER-TODO" use_default_forbid=1
allow=() lock=() forbid=() runs=()
ignore=('*__pycache__/*' '*.pyc' '.pytest_cache/*' '*/.pytest_cache/*' '.mypy_cache/*' '.ruff_cache/*' 'node_modules/*' '*/node_modules/*' '.coverage' 'coverage/*' '*.tsbuildinfo')
while (($#)); do
  case $1 in
    --base) base=${2:-}; shift 2 ;;
    --allow) allow+=("${2:-}"); shift 2 ;;
    --lock) lock+=("${2:-}"); shift 2 ;;
    --marker) marker=${2:-}; shift 2 ;;
    --forbid) forbid+=("${2:-}"); shift 2 ;;
    --no-default-forbid) use_default_forbid=0; shift ;;
    --run) runs+=("${2:-}"); shift 2 ;;
    --ignore) ignore+=("${2:-}"); shift 2 ;;
    *) die "unknown option: $1" ;;
  esac
done
[[ -n $base ]] || die "--base is required (use: gate.sh snapshot)"
((${#allow[@]})) || die "at least one --allow is required"
git rev-parse --verify --quiet "$base^{tree}" >/dev/null || die "base $base is not a tree or commit"

if ((use_default_forbid)); then
  forbid+=(
    '@pytest\.mark\.(skip|xfail)' 'unittest\.skip' '\b(it|describe|test)\.(skip|only)\(' '\bx(it|describe)\('
    '#\[ignore\]' '\[Ignore\]|\[Fact\(Skip' 't\.Skip\(' 'GTEST_SKIP|DISABLED_'
    '@ts-(ignore|nocheck)|eslint-disable' '# *type: *ignore|# *noqa|# *pragma: *no cover'
    '#\[allow\(' 'NOLINT'
  )
fi

fail=0
report() { echo "FAIL  $*"; fail=1; }
ok() { echo "ok    $*"; }

now=$(snapshot) || die "snapshot of current tree failed"
mapfile -t changed < <(git diff --name-only --no-renames "$base" "$now" | while IFS= read -r f; do matches "$f" "${ignore[@]}" || echo "$f"; done)

# 1. Scope and locks
out_of_scope=0 locked_hit=0
for f in "${changed[@]}"; do
  if ((${#lock[@]})) && matches "$f" "${lock[@]}"; then report "locked path changed: $f"; locked_hit=1; continue; fi
  matches "$f" "${allow[@]}" || { report "changed outside allowed files: $f"; out_of_scope=1; }
done
((out_of_scope || locked_hit || ${#changed[@]} == 0)) || ok "scope: ${#changed[@]} changed file(s), all allowed, no locked path touched"
((${#changed[@]})) || report "no changes at all"

# 2. Stub markers left in any allowed file (changed or not)
mapfile -t allowed_files < <(git ls-files -co --exclude-standard | while IFS= read -r f; do matches "$f" "${allow[@]}" && echo "$f"; done)
left=0
for f in "${allowed_files[@]}"; do
  [[ -f $f ]] || continue
  if grep -nF -- "$marker" "$f" >/dev/null; then
    grep -nF -- "$marker" "$f" | sed "s|^|FAIL  stub left: $f:|"; left=1; fail=1
  fi
done
((left)) || ok "no '$marker' left in ${#allowed_files[@]} allowed file(s)"

# 3. Forbidden patterns in added lines
added=$( ((${#changed[@]})) && git diff -U0 --no-renames "$base" "$now" -- "${changed[@]}" | grep -E '^\+[^+]' || true)
hit=0
for re in "${forbid[@]}"; do
  m=$(grep -E -- "$re" <<<"$added" || true)
  [[ -n $m ]] && { report "forbidden pattern /$re/ added:"; sed 's/^/        /' <<<"$m"; hit=1; }
done
((hit)) || ok "no forbidden patterns in added lines"

# 4. Commands
for c in "${runs[@]}"; do
  log=$(mktemp)
  if bash -c "$c" >"$log" 2>&1; then ok "run: $c"
  else report "run: $c (exit $?)"; tail -n 25 "$log" | sed 's/^/        /'; fi
  rm -f "$log"
done

echo
if ((fail)); then echo "GATE: FAIL"; exit 1; else echo "GATE: PASS"; exit 0; fi
