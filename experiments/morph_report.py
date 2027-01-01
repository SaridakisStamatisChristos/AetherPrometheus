"""Reproduce the v30 tables and matched interventions from the raw archive."""
import json
import subprocess
import sys
from statistics import mean
from islands_report import compare

names = "full solitary no-field no-edges no-flow uniform blind fixed-edges neutral".split()
bases = (201000, 202000)


def load(path):
    rows = {}
    with open(path) as file:
        for row in map(json.loads, file):
            key = row["seed"], row["age"], row["mode"]
            assert key not in rows and len(row["agents"]) == 64
            for *genes, m, scores in row["agents"]:
                assert len(genes) == 4 and len(scores) == 12
                assert m[0]-m[1] == m[2] >= -256
                assert 0 <= m[-1] == 1+m[3]-m[4] <= 9
                assert m[6] >= m[7]
                if key[2] == 1:
                    assert m[3] == m[6] == m[9] == 0
                if key[2] == 3:
                    assert m[6] == m[8] == 0
                if key[2] == 4:
                    assert m[9] == 0
            rows[key] = row
    assert len(rows) == 1008
    return rows


def summary(agents):
    return [mean(col) for col in zip(*(
        [m[2]/4096, *m[3:9], m[9]/128, m[10], min(s)/8192,
         sum(s[4:6]+s[10:])/32768, int(min(s)>40960)]
        for *_, m, s in agents))]


def replay(rows, binary, base):
    cohort = [(seed, a) for seed in range(base, base+24)
              for a in rows[seed, 1000, 0]["agents"]]
    data = "".join(" ".join(map(str, [seed]+sum(a[:4], [])))+"\n" for seed, a in cohort)
    out = subprocess.check_output([binary, "assay"], input=data, text=True)
    stream = iter(out.splitlines())
    print("Within-genome transfer at 1000. Full minus intervention, mean daily net")
    results = [[json.loads(next(stream)) for _ in names] for _ in cohort]
    assert not list(stream)
    assert all(a[-1] == scores[0] for (_, a), scores in zip(cohort, results))
    for k, name in enumerate(names[1:-1]+["silent-links"], 1):
        diff = [(sum(s[0])-sum(s[k]))/(12*8192) for s in results]
        compare(name, [mean(diff[i:i+64]) for i in range(0, len(diff), 64)])
        print("  changed score vectors", sum(s[0]!=s[k] for s in results),
              "passes", sum(min(s[k])>40960 for s in results))


def report(rows, binary):
    for base in bases:
        print("Panel", base)
        print("age design net/day births deaths switches formed pruned signals flow cells weakest withheld passes")
        for age in (0, 120, 1000):
            groups = {}
            for k, name in enumerate(names):
                if age == 1000 and k not in (0, 1, 8):
                    continue
                group = [summary(rows[seed, age, k]["agents"]) for seed in range(base, base+24)]
                groups[k] = group
                avg = list(map(mean, zip(*group)))
                print(age, name, *("%.4f" % x for x in avg[:-1]), round(avg[-1]*1536))
            if age:
                for k in groups.keys()-{0}:
                    compare("ecology full minus "+names[k],
                            [a[0]-b[0] for a, b in zip(groups[0], groups[k])])
        replay(rows, binary, base)


if __name__ == "__main__":
    report(load(sys.argv[1]), sys.argv[2])
