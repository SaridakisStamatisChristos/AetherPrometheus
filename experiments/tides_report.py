"""Recompute individual breadth metrics. Use simulations as statistical units."""
import csv
import json
from statistics import mean
import sys
from islands_report import compare

NAMES = ("complete", "residents", "stable", "private", "refill", "forget", "reference")
FIELDS = ("native", "withheld", "minimum", "passes", "silent", "reset", "ecology", "secondary")


def aggregate(row):
    people = row["individuals"]
    assert len(people) == 64
    assert all(len(p) == 12 and all(-64 <= x <= 2560 for x in p) for p in people)
    totals = [sum(p[k]+p[k+6] for p in people) for k in range(6)]
    assert totals == row["totals"]
    native = sum(p[i//16]+p[6+i//16] for i, p in enumerate(people))
    assert native == row["native"]
    assert sum(map(min, people)) == row["worst"]
    assert sum(min(p) > 1280 for p in people) == row["general"]
    food, cost, travel, shocks, scarce, secondary = row["ecosystem"]
    assert travel == 768 and 0 <= shocks <= 128 and 0 <= scarce <= 2048
    assert 0 <= secondary <= food <= 81920 and 0 <= cost <= 2048
    return (native/32768, sum(totals[4:])/65536, row["worst"]/16384, row["general"],
            row["silent"]/65536, row["reset"]/65536, (food-cost)/8192, secondary/8192)


def load(path):
    with open(path) as log:
        rows = list(map(json.loads, log))
    data = {(r["design"], r["generation"], r["seed"]): aggregate(r) for r in rows}
    assert len(rows) == len(data) == 432
    assert set(data) == {(m, t, b+i) for b in (181000, 182000) for i in range(24)
                         for m in range(7) for t in ((120, 1000) if m in (0, 6) else (120,))}
    return data


def report(data, races, base):
    print("Panel", base, "energy per day except passes (individual count)")
    print("design generation", *FIELDS)
    for t in (120, 1000):
        group = {}
        for m, name in enumerate(NAMES):
            if (m, t, base) not in data:
                continue
            group[m] = [data[m, t, base+i] for i in range(24)]
            print(name, t, *(round(sum(col) if j == 3 else mean(col), 6)
                             for j, col in enumerate(zip(*group[m]))))
        for index in (1, 2, 6):
            compare("complete minus reference "+FIELDS[index],
                    [a[index]-b[index] for a, b in zip(group[0], group[6])])
        scores = [races[base+i, t] for i in range(24)]
        print("mixed contest complete / reference", *(round(mean(c), 6) for c in zip(*scores)))
        compare("mixed contest", [a-b for a, b in scores])


if __name__ == "__main__":
    data = load(sys.argv[1])
    with open(sys.argv[2]) as log:
        races = {(int(s), int(t)): (int(a)/65536, int(b)/65536) for s, t, a, b in csv.reader(log)}
    assert len(races) == 96
    with open(sys.argv[3], "w") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(("design", "generation", "seed", *FIELDS))
        for (m, t, s), values in sorted(data.items()):
            writer.writerow((NAMES[m], t, s, *(round(v, 6) for v in values)))
    for base in (181000, 182000):
        report(data, races, base)
