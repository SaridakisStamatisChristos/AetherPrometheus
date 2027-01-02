#!/usr/bin/env bash
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
pids=()
for j in {0..3}; do
    (
        for i in {8..11}; do "$1" batch "$i" "$j" > "$tmp/main-$i-$j"; done
    ) &
    pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
cat "$tmp"/main-{8..11}-{0..3} > challenge40.csv
