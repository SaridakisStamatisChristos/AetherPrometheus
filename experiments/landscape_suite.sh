#!/usr/bin/env bash
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
build=(-std=c++17 -Wall -Wextra -Werror)
g++ "${build[@]}" -O2 -fsanitize=undefined -fno-sanitize-recover=all experiments/landscape_checks.cpp -o "$tmp/check"
"$tmp/check"
g++ "${build[@]}" -O3 experiments/landscape.cpp -o "$tmp/grow"
pids=()
for j in {0..3}; do
    (
        for i in {0..7}; do
            "$tmp/grow" batch "$i" "$j" > "$tmp/run-$i-$j"
        done
    ) &
    pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
cat "$tmp"/run-{0..7}-{0..3} > landscape.csv
sha256sum --check experiments/landscape.sha256
python3 experiments/landscape_report.py landscape.csv > "$tmp/results"
diff -u experiments/landscape_results.txt "$tmp/results"
"$tmp/grow" trace 0 211000 1000 > "$tmp/trace"
python3 experiments/landscape_view.py "$tmp/trace" > "$tmp/world.svg"
cmp experiments/landscape.svg "$tmp/world.svg"
cmp experiments/landscape.csv landscape.csv
