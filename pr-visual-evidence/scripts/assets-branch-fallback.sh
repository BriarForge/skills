#!/usr/bin/env bash
# For when gh --attach can't be used (a PR from a fork into a repo you can't write
# to, or gh older than 2.105): push images to an assets
# branch of your fork and print commit-pinned raw URLs as Markdown, so a PR or
# issue body can embed them. On a repo you can write to, use `gh --attach` instead.
#
#   assets-branch-fallback.sh <owner/repo> <branch> <subdir> <image>...
#   assets-branch-fallback.sh you/project issue-assets fix-123 before.png after.png
#
# The branch holds only images (it is created as an orphan if missing), so PR
# branches stay code only. Never delete it: merged PRs keep pointing at it.
set -euo pipefail

[[ $# -ge 4 ]] || { echo "usage: $0 <owner/repo> <branch> <subdir> <image>..." >&2; exit 2; }
repo=$1 branch=$2 subdir=$3
shift 3
for f in "$@"; do [[ -f $f ]] || { echo "no such file: $f" >&2; exit 1; }; done

remote="https://github.com/$repo.git"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

if git ls-remote --exit-code --heads "$remote" "$branch" >/dev/null 2>&1; then
  git clone -q --depth 1 --branch "$branch" "$remote" "$work/repo"
else
  git init -q -b "$branch" "$work/repo"
fi

mkdir -p "$work/repo/$subdir"
cp "$@" "$work/repo/$subdir/"
git -C "$work/repo" add -A
git -C "$work/repo" commit -q -m "Images for $subdir"
git -C "$work/repo" push -q "$remote" "HEAD:$branch"
sha=$(git -C "$work/repo" rev-parse HEAD)

status=0
for f in "$@"; do
  name=$(basename "$f")
  url="https://raw.githubusercontent.com/$repo/$sha/$subdir/$name"
  code=$(curl -s -o /dev/null -w '%{http_code}' "$url")
  [[ $code == 200 ]] || { echo "warning: $url returned $code" >&2; status=1; }
  echo "![${name%.*}]($url)"
done
exit $status
