#!/usr/bin/env bash
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
pids=()
for j in {0..3}; do
    (
        for i in {0..9}; do
            "$1" batch "$i" "$j" > "$tmp/main-$i-$j"
        done
        for i in {1..9}; do
            "$1" fork "$i" "$j" > "$tmp/fork-$i-$j"
        done
        "$1" long 0 "$j" > "$tmp/long-$j"
    ) &
    pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
cat "$tmp"/main-{0..9}-{0..3} > relations.csv
cat "$tmp"/fork-{1..9}-{0..3} > forks.csv
cat "$tmp"/long-{0..3} > succession.csv
