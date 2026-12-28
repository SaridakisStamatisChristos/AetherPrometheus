"""Compare evolved rules under new weather with and without deliveries."""
import argparse
import json
from math import comb
from statistics import mean

from exchange import MODES, climate, evolve, season

DAYS = 48
TRIALS = 8
ARMS = ("open", "closed", "block0", "block1", "flat", "perish", "forget",
        "expensive", "rematch")


def evaluate(pop, seed):
    trials = []
    for i in range(TRIALS):
        weather = climate(f"valley-test/{seed}/{i}", DAYS)
        pair = pop[i]
        trial = {a: season(pair, weather, a) for a in ARMS[:-1]}
        trial["rematch"] = season([pair[0], pop[(i+1) % TRIALS][1]], weather)
        trials.append(trial)
    return trials


def experiment(seed):
    row = dict(seed=seed)
    for mode in MODES:
        pop = evolve(seed, mode)
        row[mode] = dict(policies=pop, trials=evaluate(pop, seed))
    return row


def totals(row, mode, arm):
    trials = row[mode]["trials"]
    return [sum(t[arm]["energy"][i] for t in trials) for i in range(2)]


def report(rows):
    for mode in MODES:
        trials = [t for r in rows for t in r[mode]["trials"]]
        for arm in ARMS:
            samples = [t[arm] for t in trials]
            rates = [mean(sum(s[k]) for s in samples)/(2*DAYS)
                     for k in ("energy", "meals", "sent", "local")]
            print(mode, arm, *[round(v, 5) for v in rates],
                  round(mean(s["opposite"] for s in samples)/DAYS, 5))
        both = 0
        for row in rows:
            e = totals(row, mode, "open")
            both += all(e[i] > totals(row, mode, "closed")[i] and
                        e[i] > totals(row, mode, f"block{1-i}")[i] for i in range(2))
        print(mode, "bilateral dependence", both)
        print(mode, "both beat adapted isolation", sum(
            all(a > b for a, b in zip(totals(r, mode, "open"), totals(r, "closed", "closed")))
            for r in rows))
        diff = [sum(totals(r, mode, "open")) - sum(totals(r, "closed", "closed"))
                for r in rows]
        n = len(diff)-diff.count(0)
        wins = sum(d > 0 for d in diff)
        print(mode, "vs adapted isolation", wins, n,
              sum(comb(n,k) for k in range(wins,n+1))/2**n)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--holdout", action="store_true")
    parser.add_argument("--log", type=argparse.FileType("w"))
    args = parser.parse_args()
    base = 620000 if args.holdout else 610000
    rows = []
    for seed in range(base, base+64):
        rows.append(experiment(seed))
        if args.log:
            print(json.dumps(rows[-1]), file=args.log, flush=True)
    report(rows)
