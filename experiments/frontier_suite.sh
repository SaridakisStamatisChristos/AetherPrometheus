#!/usr/bin/env bash
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
build=(-std=c++17 -Wall -Wextra -Werror)
g++ "${build[@]}" -O2 -fsanitize=undefined -fno-sanitize-recover=all experiments/frontier_checks.cpp -o "$tmp/check"
"$tmp/check"
g++ "${build[@]}" -O3 experiments/frontier.cpp -o "$tmp/world"
"$tmp/world" run 0 241000 271 "$tmp/state" >/dev/null
"$tmp/world" run 0 241000 1024 "$tmp/state" >"$tmp/resumed"
"$tmp/world" run 0 241000 1024 "$tmp/direct" >"$tmp/unbroken"
cmp "$tmp/state" "$tmp/direct"
cmp "$tmp/resumed" "$tmp/unbroken"
if "$tmp/world" run 1 241000 1024 "$tmp/state"; then exit 1; fi
if "$tmp/world" run 0 241000 512 "$tmp/state"; then exit 1; fi
echo corrupt >>"$tmp/state"
if "$tmp/world" run 0 241000 1024 "$tmp/state"; then exit 1; fi
bash experiments/frontier_batch.sh "$tmp/world"
sha256sum --check experiments/frontier.sha256
python3 experiments/frontier_report.py frontier.csv frontier_forks.csv > "$tmp/results"
diff -u experiments/frontier_results.txt "$tmp/results"
"$tmp/world" view 0 241000 4096 32 > frontier.jsonl
"$tmp/world" ledger 0 241000 4096 > innovations.csv 2>"$tmp/end"
sed -n '8p' frontier.csv | cmp - "$tmp/end"
python3 experiments/frontier_package.py
