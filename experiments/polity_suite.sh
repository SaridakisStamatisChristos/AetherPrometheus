#!/usr/bin/env bash
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
build=(-std=c++17 -Wall -Wextra -Werror)
g++ "${build[@]}" -O2 -fsanitize=undefined -fno-sanitize-recover=all experiments/polity_checks.cpp -o "$tmp/check"
"$tmp/check"
g++ "${build[@]}" -O3 experiments/polity.cpp -o "$tmp/world"
"$tmp/world" run 0 281000 271 "$tmp/state" >/dev/null
"$tmp/world" run 0 281000 512 "$tmp/state" >"$tmp/resumed"
"$tmp/world" run 0 281000 512 "$tmp/direct" >"$tmp/control"
cmp "$tmp/state" "$tmp/direct"
cmp "$tmp/resumed" "$tmp/control"
if "$tmp/world" run 1 281000 512 "$tmp/state"; then exit 1; fi
echo corrupt >>"$tmp/state"
if "$tmp/world" run 0 281000 512 "$tmp/state"; then exit 1; fi
bash experiments/polity_batch.sh "$tmp/world"
bash experiments/polity_forks.sh "$tmp/world"
sha256sum --check experiments/polity.sha256
sed -n '4p' polity.csv | cmp - "$tmp/control"
python3 experiments/polity_report.py > "$tmp/results"
diff -u experiments/polity_results.txt "$tmp/results"
python3 experiments/polity_audit.py "$tmp/world" > "$tmp/audit"
diff -u experiments/polity_audit.txt "$tmp/audit"
python3 experiments/polity_atlas.py
