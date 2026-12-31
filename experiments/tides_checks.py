"""Cross-process restarts and independent replay of 12 scores per agent."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from abstraction_replay import CODES, simulate
from abstraction_report import SCANNER


def run(mode, seed, stop, path, fail=False):
    args = [sys.argv[1], "run", str(mode), str(seed), str(stop), str(path)]
    result = subprocess.run(args, text=True, capture_output=True)
    assert (result.returncode != 0) == fail, (args, result.stderr)
    if not fail:
        return json.loads(result.stdout)


def replay(row, checkpoint, orders):
    days = []
    for order in orders:
        assert sorted(order) == list("0"*16+"1"*16+"2"*16+"3"*16)
        for code in CODES:
            ports = [(int(x), 1-int(x)) for x in code]
            days.append([(ports, [int(x)], int(code[int(x)])) for x in order])
    assert len(days) == 12
    assert min(simulate(SCANNER, 0, d, 0, True)[2] for d in days) > 1280
    silent = reset = 0
    for i, line in enumerate(checkpoint.read_text().splitlines()[1:65]):
        _, _, _, table, n, *v = map(int, line.split())
        assert len(v) == 4+5*n
        g = [v[:4], [table]] + [v[j:j+5] for j in range(4, len(v), 5)]
        assert [simulate(g, 4, d, 0, True)[2] for d in days] == row["individuals"][i]
        for j in (4, 5, 10, 11):
            silent += simulate(g, 4, days[j], 4, True)[2]
            reset += simulate(g, 4, days[j], 8, True)[2]
    assert (silent, reset) == (row["silent"], row["reset"])


if __name__ == "__main__":
    orders = Path(sys.argv[2]).read_text().splitlines()
    with open(sys.argv[3]) as log:
        expected = {(r["design"], r["seed"], r["generation"]): r for r in map(json.loads, log)}
    with tempfile.TemporaryDirectory() as work:
        for mode in range(7):
            seed = 181000 if mode%2 == 0 else 182000
            a, b = [Path(work)/f"{mode}.{k}" for k in ("whole", "split")]
            target = 1000 if mode == 0 else 120
            run(mode, seed, 53, b)
            run((mode+1)%7, seed, 54, b, True)
            run(mode, seed+1, 54, b, True)
            result = run(mode, seed, target, b)
            assert result == run(mode, seed, target, a) == expected[mode, seed, target]
            assert a.read_bytes() == b.read_bytes()
            replay(result, a, orders[:2] if seed == 181000 else orders[2:])
    print("Seven restart checks and 5,376 independent mapping replays passed")
