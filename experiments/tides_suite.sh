#!/usr/bin/env bash
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
build=(-std=c++17 -Wall -Wextra -Werror)
g++ "${build[@]}" -O2 -fsanitize=undefined -fno-sanitize-recover=all experiments/tides_checks.cpp -o "$tmp/check"
"$tmp/check" > "$tmp/orders"
g++ "${build[@]}" -O3 experiments/generalists.cpp -o "$tmp/tides"
pids=()
for j in {0..3}; do
    (
        for i in {0..6}; do
            "$tmp/tides" batch "$i" "$j" > "$tmp/run-$i-$j"
        done
        "$tmp/tides" race "$j" > "$tmp/race-$j"
    ) &
    pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
cat "$tmp"/run-{0..6}-{0..3} > tides.jsonl
sha256sum --check experiments/tides.sha256
cat "$tmp"/race-{0..3} > "$tmp/contests"
cmp experiments/tides_contests.csv "$tmp/contests"
python3 experiments/tides_checks.py "$tmp/tides" "$tmp/orders" tides.jsonl
python3 experiments/tides_report.py tides.jsonl "$tmp/contests" "$tmp/runs" > "$tmp/report"
diff -u experiments/tides_results.txt "$tmp/report"
cmp experiments/tides_runs.csv "$tmp/runs"
cat "$tmp/report"
