#!/usr/bin/env bash
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
build=(-std=c++17 -Wall -Wextra -Werror)
g++ "${build[@]}" -O2 -fsanitize=undefined -fno-sanitize-recover=all experiments/abstraction_checks.cpp -o "$tmp/check"
"$tmp/check"
g++ "${build[@]}" -O3 experiments/abstraction.cpp -o "$tmp/evolve"
pids=()
for mode in 0 1 2 3 4; do
    "$tmp/evolve" "$mode" > "$tmp/$mode" &
    pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
cat "$tmp"/{0,1,2,3,4} > abstraction.jsonl
sha256sum --check experiments/abstraction.sha256
python3 experiments/abstraction_report.py abstraction.jsonl > "$tmp/results" &
report=$!
python3 experiments/abstraction_replay.py abstraction.jsonl
wait "$report"
diff -u experiments/abstraction_results.txt "$tmp/results"
cat "$tmp/results"
