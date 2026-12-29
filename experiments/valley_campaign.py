"""Matched pressure sweep. Empty worlds contribute zero after extinction."""
import argparse
import json
from math import comb
from statistics import mean

from valley import ARMS, CONTACT, DAYS, PRESSURES, simulate

COUNT = 32


def summary(trace):
    return [sum(day[i] for day in trace[DAYS//2:]) for i in range(11)] + [trace[CONTACT-1][0], trace[DAYS//2-1][0], trace[-1][0]]


def run(seed, pressure):
    return dict(seed=seed, pressure=pressure,
                arms={a: summary(simulate(seed, pressure, a)) for a in ARMS})


def report(rows):
    for p in PRESSURES:
        group = [r["arms"] for r in rows if r["pressure"] == p]
        for arm in ARMS:
            samples = [r[arm] for r in group]
            exposure = sum(s[0]+s[-2]-s[-1] for s in samples)
            print("meals per living agent-day", sum(s[1] for s in samples)/exposure if exposure else None)
            print(p, arm, "extinct", sum(s[-1] == 0 for s in samples),
                  "extinct before contact", sum(s[-3] == 0 for s in samples),
                  "extinct before cutoff", sum(s[-2] == 0 for s in samples), "daily means", [round(mean(v)/(DAYS//2), 4) for v in list(zip(*samples))[:-3]])
        for control in ("closed", "embargo"):
            diff = [r["open"][1]-r[control][1] for r in group]
            wins = sum(d > 0 for d in diff)
            n = len(diff)-diff.count(0)
            print(p, control, "meal wins", wins, n,
                  "two-sided", min(1, 2*sum(comb(n,k) for k in range(min(wins,n-wins)+1))/2**n))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--holdout", action="store_true")
    parser.add_argument("--log", type=argparse.FileType("w"))
    args = parser.parse_args()
    base = 820000 if args.holdout else 810000
    rows = []
    for seed in range(base, base+COUNT):
        for pressure in PRESSURES:
            rows.append(run(seed, pressure))
            if args.log:
                print(json.dumps(rows[-1]), file=args.log, flush=True)
    report(rows)
