#!/usr/bin/env bash
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
build=(-std=c++17 -Wall -Wextra -Werror)
g++ "${build[@]}" -O2 -fsanitize=undefined -fno-sanitize-recover=all experiments/morph_checks.cpp -o "$tmp/check"
"$tmp/check"
g++ "${build[@]}" -O3 experiments/morphogenesis.cpp -o "$tmp/grow"
pids=()
for j in {0..3}; do
    (
        for i in {0..8}; do
            "$tmp/grow" batch "$i" "$j" > "$tmp/run-$i-$j"
        done
    ) &
    pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
cat "$tmp"/run-{0..8}-{0..3} > morph.jsonl
sha256sum --check experiments/morph.sha256
"$tmp/grow" run 0 201000 101 "$tmp/checkpoint" >/dev/null
"$tmp/grow" run 0 201000 120 "$tmp/checkpoint" > "$tmp/resumed"
sed -n '2p' morph.jsonl | cmp - "$tmp/resumed"
if "$tmp/grow" run 0 201001 120 "$tmp/checkpoint"; then exit 1; fi
echo corrupt >> "$tmp/checkpoint"
if "$tmp/grow" run 0 201000 120 "$tmp/checkpoint"; then exit 1; fi
python3 experiments/morph_verify.py morph.jsonl
python3 experiments/morph_report.py morph.jsonl "$tmp/grow" > "$tmp/results"
diff -u experiments/morph_results.txt "$tmp/results"
"$tmp/grow" trace 0 201012 1000 10 > "$tmp/days"
python3 experiments/morph_view.py "$tmp/days" > "$tmp/body.svg"
cmp experiments/morph_body.svg "$tmp/body.svg"
