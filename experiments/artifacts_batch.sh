#!/usr/bin/env bash
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
pids=()
for j in {0..3}; do
    (
        for i in {0..7}; do
            "$1" batch "$i" "$j" > "$tmp/main-$i-$j" 2>"$tmp/pop-$i-$j" || { tail "$tmp/pop-$i-$j"; exit 1; }
        done
    ) &
    pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
cat "$tmp"/main-{0..7}-{0..3} > artifacts.csv
cat "$tmp"/pop-6-{0..3} > external.csv
