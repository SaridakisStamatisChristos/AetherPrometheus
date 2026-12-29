"""Continuous evolution with matched interventions and no restart on extinction."""
import argparse
from collections import Counter
import json
from statistics import mean

from continuous import advance, founders, ARMS

LONG = 50000
SHORT = 600
METRICS = "meals moves placements builds support inherited_reads pairs shipments mutual sanctions births deaths".split()


def simulate(seed, arm, duration):
    state = founders(seed)
    sums = Counter()
    peaks = []
    depth = turns = 0
    for day in range(1, duration+1):
        tick = advance(state, seed, day, arm, audit=True)
        for key in METRICS:
            sums[key] += tick[key]
        turns += tick["costs"]["turns"]
        depth = max(depth, tick["depth"])
        if day % 1000 == 0 or day == duration or not state["agents"]:
            peaks.append([day, tick["population"], tick["east"], tick["depth"], sums["meals"]])
        if not state["agents"]:
            break
    assert 16+sums["births"]-sums["deaths"] == len(state["agents"])
    return dict(seed=seed, arm=arm, horizon=duration, days=day, depth=depth,
                turns=turns, totals=dict(sums), checkpoints=peaks)


def campaign(base, log):
    for arm, duration, count in [("society", LONG, 4)]+[(a, SHORT, 16) for a in ARMS]:
        rows = []
        for seed in range(base, base+count):
            row = simulate(seed, arm, duration)
            rows.append(row)
            if log:
                print(json.dumps(row), file=log, flush=True)
        print(arm, duration, "depth", [r["depth"] for r in rows], "meals/day",
              mean(r["totals"]["meals"]/duration for r in rows), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--holdout", action="store_true")
    parser.add_argument("--log", type=argparse.FileType("w"))
    args = parser.parse_args()
    campaign(920000 if args.holdout else 910000, args.log)
