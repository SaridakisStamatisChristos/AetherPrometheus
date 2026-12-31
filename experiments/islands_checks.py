"""Cross-process restart, independent genealogy and v26 Python VM checks."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from abstraction_replay import CODES, simulate, worlds


def command(*args, fail=False):
    result = subprocess.run([sys.argv[1], *map(str, args)], capture_output=True, text=True)
    assert (result.returncode != 0) == fail, (args, result.stderr)
    return result.stdout


def inspect(path, row):
    lines = path.read_text().splitlines()
    seed, mode = row["seed"], row["mode"]
    assert lines[0] == f"ISLANDS27 {seed} {mode} 120" and lines[-1] == "END"
    assert len(lines) == 186
    founders = [{i} for i in range(64)]
    primary = list(range(64))
    recent = None
    rates = [70]*64
    pedigree = []
    crosses = copies = 0
    for t, line in enumerate(lines[65:-1]):
        fields = list(map(int, line.split()))
        assert len(fields) == 320
        cohort = [fields[i:i+5] for i in range(0, 320, 5)]
        pedigree.append(cohort)
        if t == 100:
            recent = [{i} for i in range(64)]
        for slot, (p, donor, event, rate, score) in enumerate(cohort):
            assert mode == 4 or p//16 == slot//16
            assert rate-rates[p] in (-5, 0, 5)
            if donor >= 0:
                assert mode != 3 and donor != p and (mode == 4 or donor//16 == slot//16)
                crosses += 1
            copies += event == 2

        def inherit(previous):
            return [previous[p] | (previous[d] if d >= 0 else set()) for p, d, *_ in cohort]

        founders = inherit(founders)
        if recent:
            recent = inherit(recent)
        primary = [primary[b[0]] for b in cohort]
        rates = [b[3] for b in cohort]
    assert (crosses, copies) == (row["cross"], row["dup"])
    assert len(set.union(*founders)) == row["founders"]
    assert len(set.union(*recent)) == row["recent"]
    assert len(set(primary)) == row["primary"]
    actual = list(csv.reader(command("lineage", path, 0).splitlines()))[1:]
    live = {0}
    expected = []
    for t in range(120, 0, -1):
        previous = set()
        for slot in sorted(live):
            b = pedigree[t-1][slot]
            expected.append([t, slot, *b])
            previous.update(x for x in b[:2] if x >= 0)
        live = previous
    assert [list(map(int, r)) for r in actual] == expected

    routes = worlds(seed*1000+900-1000000, 0)[:128]
    novel = worlds(seed+1000000, 1)[:128]
    totals = [0]*6
    for i, line in enumerate(lines[1:65]):
        rate, src, dup, table, n, *values = map(int, line.split())
        assert rate == rates[i] and len(values) == 4+5*n
        g = [values[:4], [table]] + [values[j:j+5] for j in range(4, len(values), 5)]
        habitats = []
        for reverse in (0, 1):
            wiring = CODES[(i//16) ^ reverse]
            ports = [(int(x), 1-int(x)) for x in wiring]
            habitats.append([(ports, path, sum(ports[x][0] for x in path)%2)
                             for _, path, _ in routes])
        scores = [simulate(g, 4, days, 0)[2] for days in (*habitats, novel)]
        for k, v in enumerate(scores):
            totals[k] += v
        totals[3] += rate
        if dup >= 0 and g[2+dup] != g[2+src]:
            totals[4] += 1
            g[2+dup] = g[2+src]
            totals[5] += simulate(g, 4, habitats[0], 0)[2] != scores[0]
    assert totals == row["before"], (totals, row["before"])


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as work:
        for mode in range(7):
            a, b = [Path(work)/f"{mode}.{suffix}" for suffix in ("whole", "split")]
            command("run", 171000, mode, 120, a)
            for stop in (0, 37, 100, 120):
                command("run", 171000, mode, stop, b)
            assert a.read_bytes() == b.read_bytes()
            row = json.loads(command("assay", b))
            assert row == json.loads(Path(sys.argv[2]).read_text().splitlines()[mode*48])
            inspect(b, row)
            command("run", 171001, mode, 121, b, fail=True)
            command("run", 171000, mode, 119, b, fail=True)
            assert a.read_bytes() == b.read_bytes()
            b.write_bytes(a.read_bytes()[:-20])
            command("assay", b, fail=True)
    print("All seven restart, pedigree and independent replay checks passed")
