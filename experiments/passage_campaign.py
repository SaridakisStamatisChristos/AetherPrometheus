"""Matched training, frozen transfer, causal controls and rival populations."""
import argparse
import json
from math import comb
from statistics import mean

from passage import MODES, POP, evolve, lifetime, weather

COUNT = 24
TEST = 128
ARMS = ("normal", "erase", "absent", "long", "shift", "noise", "invert", "switch")


def terrain(seed, arm):
    key = f"passage-test/{seed}"
    if arm == "shift":
        return weather(key, TEST, bias=.8)
    if arm == "noise":
        return weather(key, TEST, error=.5)
    trips = weather(key, TEST)
    return [(2 if arm == "absent" else cue ^ int(arm == "invert" or
             (arm == "switch" and t >= TEST//2)), 8 if arm == "long" else delay,
             coin, target) for t, (cue, delay, coin, target) in enumerate(trips)]


def evaluate(pop, seed, mode):
    scores = {}
    for arm in ARMS:
        trips = terrain(seed, arm)
        trials = [lifetime(g, trips, mode == "reactive" or arm == "erase") for g in pop]
        scores[arm] = [sum(t[i] for t in trials) for i in (0, 1)]
    return scores


def contest(first, second, seed):
    # One divisible meal per trip. Record twice the harvest for exact splits.
    trips = weather(f"contest/{seed}", TEST)
    result = [0, 0, 0]
    for a, b in zip(first, second, strict=True):
        x = lifetime(a, trips)[2]
        y = lifetime(b, trips, True)[2]
        for i, trip in enumerate(trips):
            hit = x[i] == trip[-1], y[i] == trip[-1]
            if all(hit):
                result[0] += 1
                result[1] += 1
            elif any(hit):
                result[hit.index(True)] += 2
            else:
                result[2] += 2
    return result


def report(rows):
    size = len(rows[0]["persistent"]["pop"])
    for mode in MODES:
        print(mode, {a: round(mean(r[mode]["scores"][a][0] for r in rows)/(TEST*size), 6)
                     for a in ARMS})
    print("contest", [round(mean(v)/(2*TEST*size), 6) for v in zip(*(r["contest"] for r in rows))])
    for mode, arm in (("persistent", "erase"), ("reactive", "normal")):
        def energy(row, name, test):
            hits, work = row[name]["scores"][test]
            return hits*1280-work
        diff = [energy(r, "persistent", "normal")-energy(r, mode, arm) for r in rows]
        wins = sum(d > 0 for d in diff)
        n = len(diff)-diff.count(0)
        print(mode, arm, "net gain/trip", mean(diff)/(128*TEST*size),
              "wins", wins, n, "p", sum(comb(n,k) for k in range(wins,n+1))/2**n)


def run(base, copy=False, size=POP):
    rows = []
    for seed in range(base, base+COUNT):
        row = dict(seed=seed, copy=copy)
        for mode in MODES:
            pop = evolve(seed, mode, copy, size)
            row[mode] = dict(pop=pop, scores=evaluate(pop, seed, mode))
        rows.append(row)
    for i, row in enumerate(rows):
        rival = rows[(i+1)%COUNT]
        row["contest"] = contest(row["persistent"]["pop"], rival["reactive"]["pop"], row["seed"])
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--large", action="store_true")
    parser.add_argument("--copy", action="store_true")
    parser.add_argument("--holdout", action="store_true")
    parser.add_argument("--log", type=argparse.FileType("w"))
    args = parser.parse_args()
    rows = run(1110000 + 10000*args.holdout + 20000*args.copy, args.copy, 100 if args.large else POP)
    if args.log:
        for row in rows:
            print(json.dumps(row), file=args.log)
    report(rows)
