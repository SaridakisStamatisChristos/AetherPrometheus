#!/usr/bin/env bash
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
pids=()
for j in {0..3}; do
    (
        for i in 0 6; do
            "$1" transfer "$i" "$j" > "$tmp/$i-$j"
        done
    ) &
    pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
cat "$tmp"/{0,6}-{0..3} > heritage.csv
