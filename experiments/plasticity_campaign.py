"""Exact balanced probes plus a cue-free relay with frozen genomes."""
import argparse
import json
from math import comb
from random import Random
from statistics import mean

from plasticity import ARMS, BLANK, POP, evolve, founders, visit


def probe(genes, mode):
    # Probability of state one, propagated over all fair resource sequences.
    rates = []
    for polarity in (0, 1):
        prob = 0.
        for day in range(32):
            hit = next_prob = 0.
            for state, mass in enumerate((1-prob, prob)):
                for food in (0, 1):
                    mark = food ^ polarity ^ int(day >= 16)
                    new, _, success = visit(genes, state, mark, food)
                    hit += mass * success / 2
                    if mode == "noise":
                        new = sum(visit(genes, state, mark, food, r)[0]
                                  for r in (0, 1)) / 2
                    next_prob += mass * new / 2
            prob = 0 if mode == "erase" else next_prob
            if polarity == 0:
                rates.append(hit / 2)
            else:
                rates[day] += hit / 2
    return rates


def relay(population, seed, cut=False):
    # Alternate initial histories. Every subsequent adult must produce
    # its own signal without seeing a mark. Newborns get only that signal.
    rng = Random(f"handoff/{seed}")
    adults = population.copy()
    states = [[0]*POP for _ in range(2)]
    trace = []
    for generation in range(11):
        young = population.copy()
        rng.shuffle(young)
        fresh = [[0]*POP for _ in range(2)]
        hits = 0
        for _ in range(24):
            for i, genes in enumerate(young):
                food = rng.getrandbits(1)
                for side in (0, 1):
                    mark = food ^ side
                    if generation:
                        states[side][i], mark, _ = visit(
                            adults[i], states[side][i], BLANK, food)
                        if cut and generation == 5:
                            mark = BLANK
                    fresh[side][i], _, hit = visit(genes, fresh[side][i], mark, food)
                    hits += hit
        # Probe both possible foods on copies of the final state.
        signs = []
        for cohort in fresh:
            total = 0
            for genes, state in zip(young, cohort):
                for food in (0, 1):
                    sent = visit(genes, state, BLANK, food)[1]
                    if sent != BLANK:
                        total += 1 if sent == food else -1
            signs.append(total)
        trace.append([*signs, hits])
        states, adults = fresh, young
    return trace


def evaluate(population, seed):
    results = {}
    for mode in ("normal", "erase", "noise"):
        curves = [probe(g, mode) for g in population]
        results[mode] = list(map(mean, zip(*curves)))
    results["relay"] = relay(population, seed)
    results["cut"] = relay(population, seed, True)
    return results


def report(rows):
    for arm in ("start", *ARMS):
        samples = [r[arm]["results"] for r in rows]
        curve = list(map(mean, zip(*(s["normal"] for s in samples))))
        rates = [curve[0], mean(curve[8:16]), curve[16], mean(curve[24:])]
        rates.extend(mean(mean(s[k][24:]) for s in samples) for k in ("erase", "noise"))
        def retained(t):
            return t[0] > 0 > t[1]
        print(arm, [round(v, 5) for v in rates],
              "opposing writes", sum(retained(s["relay"][0]) for s in samples),
              "continuous", sum(all(map(retained, s["relay"])) for s in samples),
              "final harvest", round(mean(s["relay"][-1][2]/(48*POP) for s in samples), 5))
    def late(row, arm):
        return mean(row[arm]["results"]["normal"][24:])
    for arm in ("neutral", "bare"):
        diff = [late(r, "seasonal") - late(r, arm) for r in rows]
        wins = sum(d > 0 for d in diff)
        n = len(diff) - diff.count(0)
        print(arm, "paired wins", wins, "of", n, "p",
              sum(comb(n, k) for k in range(wins, n+1)) / 2**n)


def run(seed):
    row = {"seed": seed}
    for arm in ("start", *ARMS):
        pop = founders(seed) if arm == "start" else evolve(seed, arm)
        row[arm] = dict(genomes=pop, results=evaluate(pop, seed))
    return row


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--holdout", action="store_true")
    parser.add_argument("--log", type=argparse.FileType("w"))
    args = parser.parse_args()
    start = 320000 if args.holdout else 310000
    rows = []
    for seed in range(start, start+64):
        rows.append(run(seed))
        if args.log:
            print(json.dumps(rows[-1]), file=args.log, flush=True)
    report(rows)
