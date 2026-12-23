#!/bin/sh
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
DEST="$ROOT/buildroot"
REVISION="cc30e375598767f9f26b14e0317bd6f95846e643"
URL="https://github.com/buildroot/buildroot.git"

if [ -e "$DEST" ]; then
    echo "Refusing to overwrite existing path: $DEST" >&2
    echo "Move it aside or remove it deliberately, then rerun this script." >&2
    exit 1
fi

git clone "$URL" "$DEST"
git -C "$DEST" checkout "$REVISION"

echo
echo "Buildroot checkout ready:"
git -C "$DEST" rev-parse HEAD
