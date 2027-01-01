#!/usr/bin/env bash
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
pids=()
for j in {0..3}; do
    "$1" trial 0 "$j" champion.txt >"$tmp/t-$j" &
    pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
cat "$tmp"/t-{0..3} > transplants.csv
