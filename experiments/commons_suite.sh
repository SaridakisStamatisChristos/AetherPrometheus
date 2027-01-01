#!/usr/bin/env bash
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
build=(-std=c++17 -Wall -Wextra -Werror)
g++ "${build[@]}" -O2 -fsanitize=undefined -fno-sanitize-recover=all experiments/commons_checks.cpp -o "$tmp/check"
"$tmp/check"
g++ "${build[@]}" -O3 experiments/commons.cpp -o "$tmp/world"
"$tmp/world" run 0 271000 271 "$tmp/state" >/dev/null
"$tmp/world" run 0 271000 512 "$tmp/state" >"$tmp/resumed"
"$tmp/world" run 0 271000 512 "$tmp/direct" >"$tmp/control"
cmp "$tmp/state" "$tmp/direct"
cmp "$tmp/resumed" "$tmp/control"
if "$tmp/world" run 1 271000 512 "$tmp/state"; then exit 1; fi
echo corrupt >>"$tmp/state"
if "$tmp/world" run 0 271000 512 "$tmp/state"; then exit 1; fi
bash experiments/commons_batch.sh "$tmp/world"
bash experiments/commons_forks.sh "$tmp/world"
sha256sum --check experiments/commons.sha256
sed -n '1p' commons.csv | cmp - "$tmp/control"
python3 experiments/commons_report.py commons.csv shocks.csv > "$tmp/results"
diff -u experiments/commons_results.txt "$tmp/results"
"$tmp/world" trace 0 271017 16384 technology37.csv >chronicle.csv
"$tmp/world" view 0 271017 16384 0 >long37.csv
for i in 0 1 4; do "$tmp/world" view 0 271017 3072 "$i" >"view37-$i.csv"; done
python3 experiments/commons_audit.py > "$tmp/audit"
diff -u experiments/commons_audit.txt "$tmp/audit"
python3 experiments/commons_package.py
