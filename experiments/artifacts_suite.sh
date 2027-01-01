#!/usr/bin/env bash
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
build=(-std=c++17 -Wall -Wextra -Werror)
g++ "${build[@]}" -O2 -fsanitize=undefined -fno-sanitize-recover=all experiments/artifacts_checks.cpp -o "$tmp/check"
"$tmp/check"
g++ "${build[@]}" -O3 experiments/artifacts.cpp -o "$tmp/world"
"$tmp/world" run 0 261000 271 "$tmp/state" >/dev/null
"$tmp/world" run 0 261000 512 "$tmp/state" >"$tmp/resumed"
"$tmp/world" run 0 261000 512 "$tmp/direct" >"$tmp/control"
cmp "$tmp/state" "$tmp/direct"
cmp "$tmp/resumed" "$tmp/control"
if "$tmp/world" run 1 261000 512 "$tmp/state"; then exit 1; fi
echo corrupt >>"$tmp/state"
if "$tmp/world" run 0 261000 512 "$tmp/state"; then exit 1; fi
bash experiments/artifacts_batch.sh "$tmp/world"
bash experiments/artifacts_transfer.sh "$tmp/world"
sha256sum --check experiments/artifacts.sha256
sed -n '1p' artifacts.csv | cmp - "$tmp/control"
python3 experiments/artifacts_report.py artifacts.csv heritage.csv > "$tmp/results"
diff -u experiments/artifacts_results.txt "$tmp/results"
"$tmp/world" trace 0 261000 4096 > durable-events.csv
"$tmp/world" trace 6 261000 16384 > wire-events.csv
python3 experiments/artifacts_audit.py durable-events.csv 0 4096 provenance.json
python3 experiments/artifacts_audit.py wire-events.csv 6 16384 wire.json
"$tmp/world" view 0 261000 4096 32 > museum.csv
"$tmp/world" view 6 261000 16384 128 > wire.csv
python3 experiments/artifacts_package.py
