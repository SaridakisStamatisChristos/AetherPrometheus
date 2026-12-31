"""Contrasts across seeds. Includes a supplied four-slot scanning reference."""
import json
import sys
from math import comb
from statistics import mean
from calibration import BASES, FOLLOWUP, CHEAP, COUNT, SIZE, jobs, price
from calibration_campaign import DAYS, tests


def load(path):
    with open(path) as log:
        rows = list(map(json.loads, log))
    assert [(r["seed"], r["mode"]) for r in rows] == jobs()
    return {(r["seed"], r["mode"]): r for r in rows}


def scan(days, fee):
    memory = [0]*4
    correct = 0
    for i, (code, path, goal, _) in enumerate(days):
        memory[i % 4] = code[i % 4]
        correct += sum(memory[x] for x in path) % 2 == goal
    return 10*correct/len(days)-fee


def contrast(name, values):
    wins = sum(d > 0 for d in values)
    losses = sum(d < 0 for d in values)
    n = wins+losses
    tail = sum(comb(n, k) for k in range(min(wins, losses)+1))
    print(name, round(mean(values), 6), "wins", wins, "losses", losses,
          "ties", COUNT-n, "two-sided p", min(1, 2*tail/2**n))


def report(data, base):
    modes = [m for s, m in data if s == base]
    panel = {m: [data[base+i, m] for i in range(COUNT)] for m in modes}
    print("Panel", base, "pulses, correct, net, novel correct, long correct, novel long")
    for mode, rows in panel.items():
        fields = [("normal", i) for i in range(3)]+[(k, 1) for k in ("novel", "long", "novel_long")]
        print(mode, *(round(mean(r["scores"][k][i] for r in rows)/(SIZE*DAYS), 6)
                      for k, i in fields))
    main, control = ("variable", "sham") if base in BASES else (
        ("split", "split_sham") if base in FOLLOWUP else ("split_low", "split_low_sham"))
    rows = panel[main]
    print("transfer same, changed, recovery and purchases (1, 2-4, 5-8, 9-16)",
          [round(mean(r["transfer"][i] for r in rows)/(SIZE*32*d), 8)
           for i, d in enumerate((4, 4, 1, 3, 4, 8, 1, 3, 4, 8))])
    net = [r["scores"]["normal"][2]/(SIZE*DAYS) for r in rows]
    for arm in ("deny", "sham", "reset", "invert"):
        contrast("energy vs "+arm, [e-r["scores"][arm][2]/(SIZE*DAYS) for e, r in zip(net, rows)])
    contrast("energy vs sham training", [e-r["scores"]["normal"][2]/(SIZE*DAYS)
                                         for e, r in zip(net, panel[control])])
    contrast("energy vs scanner", [e-scan(tests(r["seed"], "normal"), price(main))
                                   for e, r in zip(net, rows)])
    if base in CHEAP:
        print("scanner novel accuracy", mean(scan(tests(r["seed"], "novel"), 0) for r in rows)/10)
        contrast("accuracy vs full cost", [(a["scores"]["normal"][1]-b["scores"]["normal"][1])
                                            /(SIZE*DAYS) for a, b in zip(rows, panel["split"])])


if __name__ == "__main__":
    data = load(sys.argv[1])
    for b in BASES+FOLLOWUP+CHEAP:
        report(data, b)
