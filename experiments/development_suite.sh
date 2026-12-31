#!/usr/bin/env bash
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
build=(-std=c++17 -Wall -Wextra -Werror)
g++ "${build[@]}" -O2 -fsanitize=undefined -fno-sanitize-recover=all experiments/development_checks.cpp -o "$tmp/check"
"$tmp/check"
g++ "${build[@]}" -O3 experiments/development.cpp -o "$tmp/grow"
pids=()
for j in {0..3}; do
    (
        for i in {0..8}; do
            "$tmp/grow" batch "$i" "$j" > "$tmp/run-$i-$j"
        done
    ) &
    pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
cat "$tmp"/run-{0..8}-{0..3} > development.jsonl
sha256sum --check experiments/development.sha256
python3 experiments/development_checks.py "$tmp/grow" development.jsonl "$tmp/edits"
cmp experiments/development_edits.csv "$tmp/edits"
python3 experiments/development_audit.py development.jsonl > "$tmp/audit"
python3 experiments/development_report.py development.jsonl "$tmp/audit" "$tmp/runs" "$tmp/trace" > "$tmp/results"
diff -u experiments/development_results.txt "$tmp/results"
cmp experiments/development_runs.csv "$tmp/runs"
cmp experiments/development_trace.csv "$tmp/trace"
cat "$tmp/results"
python3 experiments/development_plot.py "$tmp/trace" > "$tmp/trace.svg"
cmp experiments/development_trace.svg "$tmp/trace.svg"
