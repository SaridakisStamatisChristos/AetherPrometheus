"""Audit paired scientific campaigns; run after cargo build --release --example campaign."""
import collections
import pathlib
import subprocess
import tempfile

binary = pathlib.Path("target/release/examples/campaign")
seeds = [7, 42, 97, 251, 809, 2026, 8128, 65537]
metrics = "worlds probes solved composed delayed rejected outside_rejected outside unfinished false_accept".split()


def run(seed, rounds, folder=None):
    cmd = [str(binary), str(rounds), str(seed)]
    if folder:
        cmd.append(folder)
    records = {}
    for line in subprocess.check_output(cmd, text=True).splitlines():
        fields = dict(pair.split("=") for pair in line.split()[1:])
        name = fields.pop("mode")
        r = {key: int(v) for key, v in fields.items()}
        assert r["worlds"] == 32 * rounds
        assert r["probes"] <= 112 * rounds
        assert sum(r[k] for k in ("solved", "rejected", "unfinished", "false_accept")) == r["worlds"]
        assert r["outside_rejected"] <= r["outside"]
        assert r["seed"] == seed
        records[name] = r
    assert set(records) == {"active", "rotation", "fresh", "strict"}
    assert len({r["outside"] for r in records.values()}) == 1
    assert records["fresh"]["final"] == 0
    return records


totals = collections.defaultdict(collections.Counter)
with tempfile.TemporaryDirectory() as folder:
    for seed in seeds:
        first = run(seed, 8, folder)
        second = run(seed, 56, folder)
        continuous = run(seed, 64) if seed == seeds[0] else None
        for mode, a in first.items():
            b = second[mode]
            assert a["start"] == 0 and b["start"] == 8
            assert a["final"] == b["initial"]
            for k in metrics:
                if continuous:
                    assert continuous[mode][k] == a[k] + b[k]
                totals[mode][k] += a[k]+b[k]
            if mode != "fresh":
                assert b["initial"] > 0
        print("PAIR", seed, *(first[m]["solved"] + second[m]["solved"]
                              for m in ("active", "fresh", "rotation", "strict")), flush=True)

for name, row in totals.items():
    print("SUMMARY", name, *(f"{k}={row[k]}" for k in metrics))
assert totals["active"]["composed"] > 0
assert totals["fresh"]["composed"] == 0
assert totals["strict"]["false_accept"] == 0 and totals["strict"]["solved"] > 0
