"""Seed-level estimates, paired sign tests and isolated intervention returns."""
import json
import sys
from collections import Counter
from math import comb
from statistics import mean
from gates import BASES, COUNT, COST, MODES, SIZE, downstream, periodic, river
from gates_campaign import ARMS, LENGTH


def load(path):
    with open(path) as log:
        rows = list(map(json.loads, log))
    assert [(r["seed"], r["mode"]) for r in rows] == [
        (b+i, m) for b in BASES for i in range(COUNT) for m in MODES]
    return {(r["seed"], r["mode"]): r for r in rows}


def contrast(name, values):
    wins = sum(d > 0 for d in values)
    n = sum(d != 0 for d in values)
    tail = sum(comb(n, k) for k in range(min(wins, n-wins)+1))
    print(f"{name:24} {mean(values):+.5f} wins {wins} losses {n-wins} "
          f"ties {COUNT-n} two-sided p {min(1, 2*tail/2**n):.5g}")


def isolated(g, days):
    """Cancel just one purchase, then let both copies act freely for 8 days."""
    state = count = 0
    totals = [0]*3
    for t, (level, driver, _) in enumerate(days[:-8]):
        _, action, *links = g[2*state+level]
        state = links[downstream(level, driver, action)]
        if not action:
            continue
        count += 1
        actual, skipped = state, links[level]
        delta = -COST
        for lag, (x, y, _) in enumerate(days[t+1:t+9], 1):
            if actual != skipped:
                a = g[2*actual+x]
                b = g[2*skipped+x]
                delta += 10*((a[0] == y)-(b[0] == y)) - COST*((a[1] != 0)-(b[1] != 0))
                actual = a[2+downstream(x, y, a[1])]
                skipped = b[2+downstream(x, y, b[1])]
            if lag in (1, 4, 8):
                totals[(1, 4, 8).index(lag)] += delta
    return (count, *totals)


def returns(row, days):
    counts = Counter(tuple(map(tuple, g)) for g in row["pop"])
    sums = [0]*4
    for g, n in counts.items():
        for i, x in enumerate(isolated(g, days)):
            sums[i] += n*x
    if not sums[0]:
        raise ValueError("No eligible purchases in this population")
    return [x/sums[0] for x in sums[1:]]


def report(records, base):
    seeds = range(base, base+COUNT)
    rows = [records[s, "active"] for s in seeds]
    rivers = [river(f"test/{s}", LENGTH) for s in seeds]
    print("Panel", base, "purchase, accuracy, net energy")
    for mode in MODES:
        for arm in ARMS if mode == "active" else ("normal",):
            print(mode, arm, *(round(mean(records[s, mode]["scores"][arm][i] for s in seeds)
                                     / (SIZE*LENGTH), 6) for i in range(3)))
    energy = [r["scores"]["normal"][2]/(SIZE*LENGTH) for r in rows]
    for arm in ("deny", "sham", "reset"):
        contrast("vs "+arm, [e-r["scores"][arm][2]/(SIZE*LENGTH) for e, r in zip(energy, rows)])
    for mode in ("sham", "reactive"):
        contrast("vs evolved "+mode, [e-records[s, mode]["scores"]["normal"][2]/(SIZE*LENGTH)
                                      for e, s in zip(energy, seeds)])
    for interval in (0, 1, 2, 3, 4, 8):
        contrast(f"vs interval {interval}", [e-periodic(d, interval)/LENGTH
                                             for e, d in zip(energy, rivers)])
    print("Switch, signed change", *(mean(r["branches"][i]/r["branches"][0] for r in rows)
                                     for i in (1, 2)))
    for lag, values in zip((1, 4, 8), zip(*(returns(r, d) for r, d in zip(rows, rivers)))):
        contrast(f"isolated +{lag} days", values)


if __name__ == "__main__":
    data = load(sys.argv[1])
    for start in BASES:
        report(data, start)
