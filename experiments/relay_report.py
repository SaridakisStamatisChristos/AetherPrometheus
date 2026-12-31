"""Report population-level effects and distinguish interpolation from equivalence."""
import json
import sys
from math import comb
from statistics import mean
from relay import BASES, COUNT, COST, MODES, SIZE
from relay_campaign import ARMS, DEPTHS


def load(path):
    with open(path) as log:
        rows = list(map(json.loads, log))
    assert [(r["seed"], r["mode"]) for r in rows] == [
        (b+i, m) for b in BASES for i in range(COUNT) for m in MODES]
    return {(r["seed"], r["mode"]): r for r in rows}


def accuracy(r, arm, depth):
    denom = SIZE * (8 if arm == "independent" else 4) * 2**depth
    return r["scores"][arm][DEPTHS.index(depth)]/denom


def paid(r):
    return sum(bool(g[i][0]) for g in r["pop"] for i in range(2))/(2*SIZE)


def energy(r):
    return 10*accuracy(r, "normal", 32)-COST*paid(r)


def contrast(label, values):
    wins = sum(d > 0 for d in values)
    losses = sum(d < 0 for d in values)
    n = wins+losses
    tail = sum(comb(n, k) for k in range(min(wins, losses)+1))
    print(label, round(mean(values), 6), "wins", wins, "losses", losses,
          "ties", COUNT-n, "two-sided p", min(1, 2*tail/2**n))


def report(data, base):
    print("Panel", base, "depths", DEPTHS)
    panel = {mode: [data[base+i, mode] for i in range(COUNT)] for mode in MODES}
    for mode, rows in panel.items():
        failures = [w for r in rows for w in r["failures"]]
        perfect = failures.count(None)
        fit = sum(w is None or len(w[2]) > 3 for w in failures)
        print(mode, "states", mean(len(g)-2 for r in rows for g in r["pop"]),
              "paid", mean(map(paid, rows)), "energy", mean(map(energy, rows)))
        print("fit", fit, "universal", perfect, "of", len(failures), "populations",
              sum(None in r["failures"] for r in rows))
        for arm in ARMS if mode == "variable" else ("normal",):
            print(arm, [round(mean(accuracy(r, arm, d) for r in rows), 6) for d in DEPTHS])
    main = panel["variable"]
    contrast("energy vs free guess", [energy(r)-5 for r in main])
    for mode in ("fixed", "sham"):
        contrast("energy vs "+mode, [energy(a)-energy(b) for a, b in zip(main, panel[mode])])


if __name__ == "__main__":
    data = load(sys.argv[1])
    for base in BASES:
        report(data, base)
