"""Audit the two-process journal against the scheduled instruments."""
from pathlib import Path

alias = lambda x, y: x+y+max(0, abs(x)-3)
radius = lambda x, y: x*x+y*y
worlds = [
    alias,
    lambda x, y: x+y,
    radius,
    lambda x, y: x*y+3*max(0, abs(x)-3),
    lambda x, y: abs(x-y)-2*max(0, -y-4)**2,
    alias,
    radius,
]
raw = Path("lab.memory").read_text()
assert raw.startswith("prometheus-2\n") and raw.endswith(".\n")
episodes = raw.split("\n", 1)[1].split(".\n")[:-1]
assert len(episodes) == 14
for run, (name, counts, recalls) in enumerate([
    ("cold", [6, 6, 4, 4, 6, 5, 4], 2),
    ("warm", [5, 5, 4, 4, 5, 5, 4], 7),
]):
    for i, world in enumerate(worlds):
        rows = episodes[7*run+i].splitlines()
        if i:
            marker, x, y, value = rows.pop(0).split()
            x, y, value = int(x), int(y), int(value)
            assert marker == "!" and max(abs(x), abs(y)) <= 7
            assert worlds[i-1](x, y) != value == world(x, y)
        assert len(rows) == counts[i]
        seen = set()
        for row in rows:
            x, y, value = map(int, row.split())
            assert max(abs(x), abs(y)) <= 7 and (x, y) not in seen
            assert value == world(x, y)
            seen.add((x, y))
    trace = Path(name+".trace").read_text()
    assert trace.count("holdout=0/216") == 7
    assert trace.count("recall=true") == recalls
    assert trace.count("knowledge=(5, 2)") == (3 if not run else 7)
    assert f"changes=6 recalls={recalls} probes={sum(counts)} checks=1574 errors=0/1512" in trace
    print(name, "journal, boundaries, costs and outcomes verified")
