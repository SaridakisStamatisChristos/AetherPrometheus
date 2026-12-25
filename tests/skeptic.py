"""Aggregate paired blocks. The last five mechanisms are absent from earlier blocks."""
from collections import Counter, defaultdict
from subprocess import check_output

rows = defaultdict(Counter)
seen = set()
keys = "solved wrong calls withdrawn demoted extra gap_probe impulse far forecasts brier gap blind".split()
for line in check_output(["target/release/examples/skeptic"], text=True).splitlines():
    seed, mode, phase, *values = line.split()
    assert (seed,mode,phase) not in seen
    seen.add((seed,mode,phase))
    r = dict(zip(keys, map(float,values), strict=True))
    assert r["calls"] <= 112*16
    if mode in ("fixed", "adaptive"):
        assert r["forecasts"] == r["withdrawn"]+r["solved"]+r["wrong"]
        assert r["gap_probe"]+r["impulse"]+r["far"] == r["forecasts"]+r["extra"]
    rows[mode,phase].update(r)
assert len(seen) == 96
for (mode,phase), r in rows.items():
    for key in ["gap","brier"]:
        r[key] /= max(1,r["forecasts"])
    print("SCORE",mode,phase,*(f"{k}={v:.5g}" for k,v in r.items()))
