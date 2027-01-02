#!/usr/bin/env bash
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
build=(-std=c++17 -Wall -Wextra -Werror)
g++ "${build[@]}" -O2 -fsanitize=undefined -fno-sanitize-recover=all experiments/thought_checks.cpp -o "$tmp/check"
"$tmp/check"
g++ "${build[@]}" -O3 experiments/thought.cpp -o "$tmp/world"
"$tmp/world" run 0 301000 271 "$tmp/state" >/dev/null
"$tmp/world" run 0 301000 512 "$tmp/state" >"$tmp/resumed"
"$tmp/world" run 0 301000 512 "$tmp/direct" >"$tmp/control"
cmp "$tmp/state" "$tmp/direct"
cmp "$tmp/resumed" "$tmp/control"
if "$tmp/world" run 1 301000 512 "$tmp/state"; then exit 1; fi
echo corrupt >>"$tmp/state"
if "$tmp/world" run 0 301000 512 "$tmp/state"; then exit 1; fi
bash experiments/thought_batch.sh "$tmp/world"
bash experiments/thought_forks.sh "$tmp/world"
bash experiments/thought_challenge.sh "$tmp/world"
bash experiments/thought_grammar.sh "$tmp/world"
sha256sum --check experiments/thought.sha256
sed -n '4p' thought.csv | cmp - "$tmp/control"
python3 experiments/thought_report.py > "$tmp/results"
diff -u experiments/thought_results.txt "$tmp/results"
"$tmp/world" trace 0 301000 4096 ledger40.csv >thoughts40.csv 2>census40.csv
sed -n '32p' thought.csv | cmp - census40.csv
python3 experiments/thought_audit.py > "$tmp/audit"
diff -u experiments/thought_audit.txt "$tmp/audit"
python3 experiments/thought_atlas.py
