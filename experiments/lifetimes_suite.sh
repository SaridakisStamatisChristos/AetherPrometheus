#!/usr/bin/env bash
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
build=(-std=c++17 -Wall -Wextra -Werror)
g++ "${build[@]}" -O2 -fsanitize=undefined -fno-sanitize-recover=all experiments/lifetimes_checks.cpp -o "$tmp/check"
"$tmp/check"
g++ "${build[@]}" -O3 experiments/lifetimes.cpp -o "$tmp/life"
pids=()
for j in {0..3}; do
    (
        for i in {0..7}; do
            "$tmp/life" batch "$i" "$j" > "$tmp/run-$i-$j"
        done
        "$tmp/life" long 0 "$j" > "$tmp/long-$j"
    ) &
    pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
cat "$tmp"/run-{0..7}-{0..3} > lifetimes.csv
cat "$tmp"/long-{0..3} > long32.csv
sha256sum --check experiments/lifetimes.sha256
"$tmp/life" trace 0 221000 4096 > "$tmp/history" 2>"$tmp/end"
sed -n '4p' lifetimes.csv | cmp - "$tmp/end"
python3 experiments/lifetimes_audit.py "$tmp/history" lifetimes.csv
python3 experiments/lifetimes_report.py lifetimes.csv long32.csv > "$tmp/results"
diff -u experiments/lifetimes_results.txt "$tmp/results"
python3 experiments/lifetimes_view.py long32.csv > "$tmp/view"
cmp experiments/lifetimes.svg "$tmp/view"
