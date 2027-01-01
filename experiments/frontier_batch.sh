#!/usr/bin/env bash
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
pids=()
for j in {0..3}; do
    (
        for i in {0..7}; do
            "$1" batch "$i" "$j" > "$tmp/$i-$j"
        done
        "$1" fork 0 "$j" > "$tmp/fork-$j"
    ) &
    pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
cat "$tmp"/{0..7}-{0..3} > frontier.csv
cat "$tmp"/fork-{0..3} > frontier_forks.csv
