"""Cross-process reproduction and segment-level ancestry checks."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from development_audit import MODES, load


def call(*args, fail=False):
    result = subprocess.run([sys.argv[1], *map(str, args)], capture_output=True, text=True)
    assert (result.returncode != 0) == fail, (args, result.stderr)
    return result.stdout


if __name__ == "__main__":
    data = {(r["design"], r["seed"], r["generation"]): r for r in load(sys.argv[2])}
    with tempfile.TemporaryDirectory() as work:
        for mode in range(len(MODES)):
            a, b = [Path(work)/f"{mode}.{k}" for k in ("whole", "split")]
            target = 1000 if mode == 0 else 120
            call("run", mode, 191000, 55, b)
            call("run", mode, 191000, 54, b, fail=True)
            call("run", (mode+1)%len(MODES), 191000, 56, b, fail=True)
            out = call("run", mode, 191000, target, b)
            assert out == call("run", mode, 191000, target, a)
            assert json.loads(out) == data[mode, 191000, target]
            assert a.read_bytes() == b.read_bytes()
            b.write_bytes(a.read_bytes()[:-12])
            call("run", mode, 191000, target, b, fail=True)
    seed, slot = 191005, 50
    lines = call("trace", 0, seed, 1000, slot).splitlines()
    history = list(map(json.loads, reversed(lines)))
    assert len(history) == 1001
    with open(sys.argv[3], "w") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(("generation", "segment", "slot", "parent", "field", "old", "new"))
        for t, (age, *segments) in enumerate(history):
            assert age == t
            for j, (index, parent, field, gene) in enumerate(segments):
                assert index//16 == slot//16
                if t == 1000:
                    assert index == slot and gene == data[0, seed, t]["agents"][slot][j]
                if not t:
                    assert parent == -1 and gene == data[0, seed, 0]["agents"][index][j]
                    continue
                prev = history[t-1][j+1]
                assert parent == prev[0]
                for k, (old, new) in enumerate(zip(prev[3], gene)):
                    if old != new:
                        assert k == field
                        writer.writerow((t, j, index, parent, field, old, new))
    print("Nine restart tests and three 1000-generation ancestry chains passed")
