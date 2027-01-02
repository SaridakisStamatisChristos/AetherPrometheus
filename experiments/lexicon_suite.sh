#!/usr/bin/env bash
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
build=(-std=c++17 -Wall -Wextra -Werror)
g++ "${build[@]}" -O2 -fsanitize=undefined -fno-sanitize-recover=all experiments/lexicon_checks.cpp -o "$tmp/check"
"$tmp/check"
g++ "${build[@]}" -O3 experiments/lexicon.cpp -o "$tmp/world"
"$tmp/world" run 0 291000 271 "$tmp/state" >/dev/null
"$tmp/world" run 0 291000 512 "$tmp/state" >"$tmp/resumed"
"$tmp/world" run 0 291000 512 "$tmp/direct" >"$tmp/control"
cmp "$tmp/state" "$tmp/direct"
cmp "$tmp/resumed" "$tmp/control"
if "$tmp/world" run 1 291000 512 "$tmp/state"; then exit 1; fi
echo corrupt >>"$tmp/state"
if "$tmp/world" run 0 291000 512 "$tmp/state"; then exit 1; fi
bash experiments/lexicon_batch.sh "$tmp/world"
bash experiments/lexicon_forks.sh "$tmp/world"
sha256sum --check experiments/lexicon.sha256
sed -n '4p' lexicon.csv | cmp - "$tmp/control"
python3 experiments/lexicon_report.py > "$tmp/results"
diff -u experiments/lexicon_results.txt "$tmp/results"
python3 experiments/lexicon_audit.py "$tmp/world" > "$tmp/audit"
diff -u experiments/lexicon_audit.txt "$tmp/audit"
python3 experiments/lexicon_lineage.py > "$tmp/lineage"
diff -u experiments/lexicon_lineage.txt "$tmp/lineage"
python3 experiments/lexicon_atlas.py
