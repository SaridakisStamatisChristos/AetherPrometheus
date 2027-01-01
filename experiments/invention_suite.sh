#!/usr/bin/env bash
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
build=(-std=c++17 -Wall -Wextra -Werror)
g++ "${build[@]}" -O2 -fsanitize=undefined -fno-sanitize-recover=all experiments/invention_checks.cpp -o "$tmp/check"
"$tmp/check"
g++ "${build[@]}" -O3 experiments/invention.cpp -o "$tmp/world"
"$tmp/world" run 0 251000 271 "$tmp/state" >/dev/null
"$tmp/world" run 0 251000 512 "$tmp/state" >"$tmp/resumed"
"$tmp/world" run 0 251000 512 "$tmp/direct" >"$tmp/control"
cmp "$tmp/state" "$tmp/direct"
cmp "$tmp/resumed" "$tmp/control"
if "$tmp/world" run 1 251000 512 "$tmp/state"; then exit 1; fi
echo corrupt >>"$tmp/state"
if "$tmp/world" run 0 251000 512 "$tmp/state"; then exit 1; fi
bash experiments/invention_batch.sh "$tmp/world"
sed -n '2p' invention.csv | cmp - "$tmp/control"
python3 experiments/invention_extract.py
bash experiments/invention_trials.sh "$tmp/world"
sha256sum --check experiments/invention.sha256
python3 experiments/invention_report.py > "$tmp/results"
diff -u experiments/invention_results.txt "$tmp/results"
"$tmp/world" lineage 0 251010 16384 > ancestry.csv 2>"$tmp/pop"
grep '^251010,' circuits.csv | cmp - "$tmp/pop"
"$tmp/world" view 0 251010 16384 128 > invention.jsonl
python3 experiments/invention_package.py
cmp experiments/circuit-lab.html circuit-lab.html
