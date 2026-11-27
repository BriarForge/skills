#!/usr/bin/env bash
# Crop a screenshot to the part that matters; optionally keep one region sharp and
# blur the rest of the crop (window contents, chats, anything private).
#
#   crop-blur.sh in.png out.png 1500x420+0+0
#   crop-blur.sh in.png out.png 1500x420+0+0 250x420+0+0   # keep the left 250px sharp
#
# Geometries are ImageMagick's WxH+X+Y. The keep-sharp one is relative to the crop.
set -euo pipefail

[[ $# -ge 3 && $# -le 4 ]] || { echo "usage: $0 <in.png> <out.png> <crop WxH+X+Y> [<keep-sharp WxH+X+Y>]" >&2; exit 2; }
in=$1 out=$2 crop=$3 keep=${4:-}
command -v magick >/dev/null || { echo "needs ImageMagick 7 (magick)" >&2; exit 1; }

if [[ -z $keep ]]; then
  magick "$in" -crop "$crop" +repage "$out"
  exit 0
fi

[[ $keep =~ ^[0-9]+x[0-9]+\+([0-9]+)\+([0-9]+)$ ]] || { echo "bad keep-sharp geometry: $keep" >&2; exit 2; }
x=${BASH_REMATCH[1]} y=${BASH_REMATCH[2]}

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
magick "$in" -crop "$crop" +repage "$tmp/base.png"
magick "$tmp/base.png" -blur 0x14 "$tmp/blur.png"
magick "$tmp/base.png" -crop "$keep" +repage "$tmp/keep.png"
magick "$tmp/blur.png" "$tmp/keep.png" -geometry "+$x+$y" -composite "$out"
echo "$out"
