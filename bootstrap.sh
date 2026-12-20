#!/bin/sh
set -eu
cd "$(dirname "$0")"
root=$PWD
pin=$(python3 -c 'from suite import PIN; print(PIN)')
tree=${RATTLE:-"$root/../rattle"}
if [ ! -e "$tree" ]; then
    git init -q "$tree"
    git -C "$tree" fetch --depth=1 https://github.com/anthropics/rattle.git "$pin"
    git -C "$tree" checkout --detach FETCH_HEAD
fi
[ "$(git -C "$tree" rev-parse HEAD)" = "$pin" ] &&
    [ -z "$(git -C "$tree" status --porcelain -- antt)" ] ||
    { echo "Need clean RATTLE checkout at $pin" >&2; exit 1; }
mkdir -p .work
build=$(mktemp -d "$root/.work/build.XXXXXX")
trap 'rm -rf "$build"' EXIT
cd "$tree/antt"
CARGO_TARGET_DIR="$build" CARGO_PROFILE_DEV_DEBUG=0 CARGO_INCREMENTAL=0 \
    rustup run 1.99.1 cargo build --locked -p antt
cp "$build/debug/antt" "$root/.work/antt"
