"""Freeze genomes. Replace residents, retaining only public records and ties."""
import argparse
import json
from math import comb
from random import Random
from statistics import mean

from institutions import MODES, N, evolve, schedule, season

ARMS = ("full", "reset", "forget", "mute", "mislabel", "peace", "unlink", "accept", "random", "closed")
COHORTS = 8
DAYS = 24


def evaluate(pop, seed, arm, audit=None):
    rng = Random(f"seats/{seed}")
    residents = pop.copy()
    legacy = None
    rows = []
    for t in range(COHORTS):
        for side in (0, 1):
            group = residents[side::2]
            rng.shuffle(group)
            residents[side::2] = group
        days = schedule(f"test/{seed}/{t}", DAYS)
        energy, stats, legacy = season(residents, days, arm, legacy, audit)
        rows.append([energy, stats, legacy])
    return rows


def run(seed):
    row = dict(seed=seed)
    for mode in MODES:
        pop = evolve(seed, mode)
        arms = ARMS if mode == "full" else (mode,)
        row[mode] = dict(pop=pop, tests={a: evaluate(pop, seed, a) for a in arms})
    return row


def totals(row, mode, arm):
    return sum(sum(e) for e, _, _ in row[mode]["tests"][arm])


def report(rows):
    for mode in MODES:
        for arm in rows[0][mode]["tests"]:
            samples = [s for row in rows for s in row[mode]["tests"][arm]]
            values = [[sum(e), *stats] for e, stats, _ in samples]
            print(mode, arm, [round(mean(v)/(N*DAYS), 5) for v in zip(*values)])
            delta = [totals(r, "full", "full")-totals(r, mode, arm) for r in rows]
            wins = sum(d > 0 for d in delta)
            n = len(delta)-delta.count(0)
            print("full wins", wins, n, sum(comb(n,k) for k in range(wins,n+1))/2**n)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--holdout", action="store_true")
    parser.add_argument("--log", type=argparse.FileType("w"))
    args = parser.parse_args()
    base = 720000 if args.holdout else 710000
    rows = []
    for seed in range(base, base+64):
        rows.append(run(seed))
        if args.log:
            print(json.dumps(rows[-1]), file=args.log, flush=True)
    report(rows)
