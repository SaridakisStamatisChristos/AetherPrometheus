#!/usr/bin/env bash
set -euo pipefail
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
campaign() {
    local base="$1" size="$2" log="$out/$1-$2.jsonl"
    shift 2
    python3 experiments/passage_campaign.py "$@" --log "$log"
    python3 experiments/passage_checks.py "$log" "$base" "$size"
}
campaign 1110000 20
campaign 1120000 20 --holdout
campaign 1130000 20 --copy
campaign 1140000 20 --copy --holdout
campaign 1130000 100 --copy --large
campaign 1140000 100 --copy --large --holdout
manifest="$PWD/experiments/passage.sha256"
(cd "$out" && sha256sum --check "$manifest")
