"""Freeze policies before testing object inheritance on unseen terrain."""
import argparse
import json
from math import comb
from random import Random
from statistics import mean

from technology import evolve, landscape, net, play

ARMS = ("intact", "locked", "reset", "shuffle", "blind", "quake",
        "freeze", "mixed", "first", "second", "drift")
MAPS = 8


def experiment(seed):
    pop = evolve(seed)
    drift = evolve(seed, True)
    results = {a: [] for a in ARMS}
    for k in range(MAPS):
        key = f"stone-test/{seed}/{k}"
        world = landscape(key)
        for arm in ARMS:
            family = pop if arm == "mixed" else [(drift if arm == "drift" else pop)[k]]
            results[arm].append(play(family, world, arm, Random(key)))
    return dict(seed=seed, pop=pop, drift=drift, results=results)


def report(rows):
    for arm in ARMS:
        runs = [run for r in rows for run in r["results"][arm]]
        print(arm, "harvest 1,8,9,16", [round(mean(run[t][0] for run in runs)/8, 5)
                                       for t in (0, 7, 8, 15)],
              "net", round(mean(map(net, runs)), 3),
              "supported and multilevel", [sum(d[i] for run in runs for d in run) for i in (2,3)])
    scores = [{a: sum(map(net, runs)) for a, runs in r["results"].items()} for r in rows]
    for arm in ("reset", "blind", "drift", "best_duplicate"):
        diff = [s["intact"] - (max(s["first"], s["second"]) if arm == "best_duplicate"
                              else s[arm]) for s in scores]
        n = len(diff)-diff.count(0)
        wins = sum(d > 0 for d in diff)
        print(arm, wins, "of", n, "p", sum(comb(n,k) for k in range(wins,n+1))/2**n)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--holdout", action="store_true")
    parser.add_argument("--log", type=argparse.FileType("w"))
    args = parser.parse_args()
    base = 520000 if args.holdout else 510000
    rows = []
    for seed in range(base, base+64):
        rows.append(experiment(seed))
        if args.log:
            print(json.dumps(rows[-1]), file=args.log, flush=True)
    report(rows)
