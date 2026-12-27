"""Frozen lineage tests on unseen maps, paired interventions and matched drift."""
import argparse
import json
from math import comb
from random import Random
from statistics import mean

from inheritance import BLANK, DEPTH, POP, SITES, VISITS, evolve, lifetime, terrain

ARMS = ("intact", "alone", "shuffle", "break", "mixed", "drift")
MAPS = 8


def trace(pop, seed, trial, arm):
    if arm not in ARMS:
        raise ValueError(arm)
    key = f"test/{seed}/{trial}"
    food, schedule = terrain(key)
    rng = Random(key)
    marks = [BLANK]*SITES
    seen = set()
    rows = []
    for t, visits in enumerate(schedule):
        if arm == "alone" or (arm == "break" and t == DEPTH//2):
            marks = [BLANK]*SITES
            seen.clear()
        if arm == "shuffle":
            rng.shuffle(marks)
        # One frozen lineage per trial, or a fresh random relative each time.
        g = pop[rng.randrange(POP) if arm == "mixed" else trial % POP]
        # Counterfactual first choices over the entire map. Never fed back.
        right = [g[m] == f for m, f in zip(marks, food)]
        old = seen.difference(visits)
        marks, hits = lifetime(g, marks, food, visits)
        rows.append([hits, sum(right), len(old), sum(right[i] for i in old)])
        seen.update(visits)
    return rows


def evaluate(pop, seed, arm):
    trials = [trace(pop, seed, k, arm) for k in range(MAPS)]
    return [[sum(values) for values in zip(*day)] for day in zip(*trials)]


def experiment(seed):
    pop = evolve(seed)
    drift = evolve(seed, True)
    results = {a: evaluate(drift if a == "drift" else pop, seed, a) for a in ARMS}
    return dict(seed=seed, pop=pop, drift=drift, results=results)


def report(rows):
    for arm in ARMS:
        runs = [r["results"][arm] for r in rows]
        print(arm, "map accuracy at 1, 4, 8, 9, 16",
              [round(mean(r[t][1] for r in runs)/(MAPS*SITES), 5)
               for t in (0, 3, 7, 8, 15)],
              "last four harvest", round(mean(d[0] for r in runs for d in r[-4:])/(MAPS*VISITS), 5))
    delta = [r["results"]["intact"][-1][1] - r["results"]["alone"][-1][1] for r in rows]
    n = len(delta)-delta.count(0)
    wins = sum(d > 0 for d in delta)
    print("paired wins", wins, "of", n, "p", sum(comb(n,k) for k in range(wins,n+1))/2**n)
    last = [r["results"]["intact"][-1] for r in rows]
    print("previously visited outside current sample", sum(d[3] for d in last)/sum(d[2] for d in last))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--holdout", action="store_true")
    parser.add_argument("--log", type=argparse.FileType("w"))
    args = parser.parse_args()
    base = 420000 if args.holdout else 410000
    rows = []
    for seed in range(base, base+64):
        rows.append(experiment(seed))
        if args.log:
            print(json.dumps(rows[-1]), file=args.log)
    report(rows)
