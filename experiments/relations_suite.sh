#!/usr/bin/env bash
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
build=(-std=c++17 -Wall -Wextra -Werror)
g++ "${build[@]}" -O2 -fsanitize=undefined -fno-sanitize-recover=all experiments/relations_checks.cpp -o "$tmp/check"
"$tmp/check"
g++ "${build[@]}" -O3 experiments/relations.cpp -o "$tmp/world"
bash experiments/relations_batch.sh "$tmp/world"
sha256sum --check experiments/relations.sha256
python3 experiments/relations_report.py relations.csv forks.csv succession.csv > "$tmp/results"
diff -u experiments/relations_results.txt "$tmp/results"
python3 experiments/relations_view.py succession.csv > "$tmp/view"
cmp experiments/relations.svg "$tmp/view"
python3 experiments/relations_audit.py relations.csv "$tmp/world" > "$tmp/pairs"
diff -u experiments/relations_pairs.txt "$tmp/pairs"
