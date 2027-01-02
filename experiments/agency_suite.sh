#!/usr/bin/env bash
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
build=(-std=c++17 -Wall -Wextra -Werror)
g++ "${build[@]}" -O2 -fsanitize=undefined -fno-sanitize-recover=all experiments/agency_checks.cpp -o "$tmp/check"
"$tmp/check"
g++ "${build[@]}" -O3 experiments/agency.cpp -o "$tmp/world"
"$tmp/world" run 0 311000 271 "$tmp/state" >/dev/null
"$tmp/world" run 0 311000 512 "$tmp/state" >"$tmp/resumed"
"$tmp/world" run 0 311000 512 "$tmp/direct" >"$tmp/control"
cmp "$tmp/state" "$tmp/direct"
cmp "$tmp/resumed" "$tmp/control"
if "$tmp/world" run 1 311000 512 "$tmp/state"; then exit 1; fi
echo corrupt >>"$tmp/state"
if "$tmp/world" run 0 311000 512 "$tmp/state"; then exit 1; fi
bash experiments/agency_batch.sh "$tmp/world"
bash experiments/agency_forks.sh "$tmp/world"
bash experiments/agency_horizon.sh "$tmp/world"
bash experiments/agency_paired.sh "$tmp/world"
sha256sum --check experiments/agency.sha256
sed -n '4p' agency.csv | cmp - "$tmp/control"
python3 experiments/agency_report.py > "$tmp/results"
diff -u experiments/agency_results.txt "$tmp/results"
"$tmp/world" trace 0 311000 4096 ledger41.csv >intentions41.csv 2>census41.csv
sed -n '32p' agency.csv | cmp - census41.csv
python3 experiments/agency_audit.py > "$tmp/audit"
diff -u experiments/agency_audit.txt "$tmp/audit"
python3 experiments/agency_atlas.py
