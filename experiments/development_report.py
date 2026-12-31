"""Founder and neutral controls, within-genome ablations and order sensitivity."""
import csv
from itertools import permutations
import sys
from statistics import mean
from development_audit import MODES, LATE, MAPS, THRESHOLD, load, play
from islands_report import compare

FIELDS = ("ecology", "withheld", "worst", "passes", "fresh", "all_maps", "triples",
          "reversal", "cells", "links", "cuts", "switches", "messages", "upkeep")


def summarize(row):
    agents = row["agents"]
    stress = [g[6] for g in agents if g[6] is not None]
    births, switches, links, cuts, messages, cells, edges, cost = row["metrics"]
    assert cost == 2*cells+edges and 2048 <= cells <= 8192
    assert 0 <= cuts <= links and 0 <= births <= 192
    if row["design"] == 2:
        assert cells == 2048 and births == 0
    if row["design"] in (1, 7):
        assert cells == 8192 and births == 0
    if row["design"] in (1, 4):
        assert switches == 0
    if row["design"] == 3:
        assert edges == messages == links == 0
    return (row["ecology"]/262144,
            mean(sum(g[3][4:6])+sum(g[3][10:]) for g in agents)/32768,
            mean(min(g[3]) for g in agents)/8192, len(stress),
            sum(s[0] > THRESHOLD for s in stress),
            sum(min(s[:2]) > THRESHOLD for s in stress),
            sum(s[2] > THRESHOLD for s in stress),
            sum(s[3] > THRESHOLD//2 for s in stress),
            cells/2048, links/64, cuts/64, switches/64, messages/64, cost/262144)


def report(data, audit, base):
    print("Panel", base, "counts for passes through reversal, other columns means")
    print("design age", *FIELDS)
    for age in (0, 120, 1000):
        group = {}
        for m, label in enumerate(MODES):
            if age == 1000 and m not in LATE:
                continue
            group[m] = [data[base+i, m, age] for i in range(24)]
            print(label, age, *(sum(x) if 3 <= j <= 7 else round(mean(x), 6)
                                for j, x in enumerate(zip(*group[m]))))
        remaining = [audit[base+i, 0, age] for i in range(24)]
        print("Develop still passing without growth, messages, switching, meal input, pruning:",
              *map(sum, zip(*remaining)))
        if age:
            for m in (1, 7, 8):
                compare("pass count develop minus "+MODES[m],
                        [a[3]-b[3] for a, b in zip(group[0], group[m])])
            compare("pass count develop minus founders",
                    [r[3]-data[base+i, 0, 0][3] for i, r in enumerate(group[0])])
            compare("ecology develop minus fixed", [a[0]-b[0] for a, b in zip(group[0], group[1])])


def order_test(rows, filename):
    # Same symbol counts, two arrangements, all permutations and balanced mappings.
    passed = [(r["seed"], i, g) for r in rows if r["design"] == 0 and r["generation"] == 1000
              for i, g in enumerate(r["agents"]) if g[6]]
    seed, slot, best = max(passed, key=lambda x: min(x[2][6][:2]))
    print("Selected by best minimum across fresh orders", seed, slot)
    with open(filename, "w") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(("order", "day", "symbol", "site", "choice", "correct",
                         "cells", "type", "bit", "message", "cumulative_ticks"))
        for k in (1, 16):
            orders = [[x for x in perm for _ in range(k)]*(16//k) for perm in permutations(range(4))]
            survivors = []
            for s, i, g in passed:
                if all(play(g, 0, seq, code) > THRESHOLD for seq in orders for code in MAPS):
                    survivors.append(s)
            results = [(play(best, 0, seq, c), seq, c) for seq in orders for c in MAPS]
            worst, seq, code = min(results)
            print("Block", k, "passing all", len(survivors), "seeds", len(set(survivors)),
                  "selected passes", sum(v > THRESHOLD for v, _, _ in results),
                  "of 144, minimum", round(worst/8192, 6), "code", code)
            trace = []
            assert play(best, 0, seq, code, record=trace) == worst
            writer.writerows([[k, *line] for line in trace])


if __name__ == "__main__":
    rows = load(sys.argv[1])
    data = {(r["seed"], r["design"], r["generation"]): summarize(r) for r in rows}
    with open(sys.argv[2]) as log:
        audited = [list(map(int, row)) for row in csv.reader(log)]
    assert len(audited) == len(data) and all(v[3] == 64 for v in audited)
    audit = {tuple(v[:3]): v[4:] for v in audited}
    assert data.keys() == audit.keys()
    with open(sys.argv[3], "w") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(("seed", "design", "generation", *FIELDS))
        for (s, m, t), values in sorted(data.items()):
            writer.writerow((s, MODES[m], t, *(round(x, 6) for x in values)))
    for base in (191000, 192000):
        report(data, audit, base)
    order_test(rows, sys.argv[4])
