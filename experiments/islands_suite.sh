#!/usr/bin/env bash
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
g++ -std=c++17 -Wall -Wextra -Werror -O3 experiments/evolvability.cpp -o "$tmp/islands"
pids=()
for mode in {0..6}; do
    "$tmp/islands" batch "$mode" > "$tmp/$mode" &
    pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
cat "$tmp"/{0..6} > "$tmp/runs"
cmp experiments/islands_runs.jsonl "$tmp/runs"
python3 experiments/islands_checks.py "$tmp/islands" "$tmp/runs"
python3 experiments/islands_report.py "$tmp/runs" > "$tmp/report"
diff -u experiments/islands_results.txt "$tmp/report"
cat "$tmp/report"
pids=()
for shard in {0..3}; do
    "$tmp/islands" extended "$shard" > "$tmp/ext$shard" &
    pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
LC_ALL=C sort "$tmp"/ext{0..3} > "$tmp/long"
cmp experiments/islands_extended.jsonl "$tmp/long"
python3 experiments/islands_extended.py "$tmp/long" "$tmp/runs" > "$tmp/extended_report"
diff -u experiments/islands_extended.txt "$tmp/extended_report"
"$tmp/islands" run 171000 0 500 "$tmp/resume"
"$tmp/islands" run 171000 0 1000 "$tmp/resume"
"$tmp/islands" run 171000 0 1000 "$tmp/whole"
cmp "$tmp/resume" "$tmp/whole"
"$tmp/islands" assay "$tmp/resume" > "$tmp/one"
head -1 "$tmp/long" | cmp - "$tmp/one"
cat "$tmp/extended_report"
