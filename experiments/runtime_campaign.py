"""Matched finite runs. Count both gains and losses from cross-domain exchange."""
from collections import Counter
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

from runtime import Runtime


def run(portable):
    totals = Counter()
    for seed in (7, 42, 97):
        with TemporaryDirectory() as home:
            def session(enabled):
                path = Path(home) / str(enabled)
                return closing(Runtime(path, seed, portable=portable, exchange=enabled))
            for length in (11, 13):
                with session(True) as shared, session(False) as isolated:
                    for _ in range(length):
                        x, y = shared.advance(), isolated.advance()
                        a, b = x["binary"], y["binary"]
                        totals["pairs"] += 1
                        totals["changed_papers"] += a["papers"] != b["papers"]
                        totals["changed_probes"] += [i for i, _ in a["readings"][64:72]] != [i for i, _ in b["readings"][64:72]]
                        totals["analogy_wins"] += a["winner"] == "analogy"
                        totals["gain"] += bool(a["exact"]) and not b["exact"]
                        totals["loss"] += bool(b["exact"]) and not a["exact"]
                        for tag, tick in (("on", x), ("off", y)):
                            result = tick["binary"]
                            totals[tag + "_exact"] += bool(result["exact"])
                            totals[tag + "_abstain"] += result["exact"] is None
                            totals[tag + "_ring"] += bool(tick["ring"]["exact"])
                            totals[tag + "_retired"] += result["birth"] is not None
                            totals[tag + "_adaptive"] += tick["costs"]["ring"] == 12
                            totals[tag + "_credits"] += sum(tick["costs"].values())
    print("UNIFIED", "portable" if portable else "full", dict(totals), flush=True)
    assert totals["pairs"] == 72 and totals["changed_probes"] > 0
    assert totals["on_credits"] == totals["off_credits"] == 72*112
    assert totals["on_exact"] - totals["off_exact"] == totals["gain"] - totals["loss"]


if __name__ == "__main__":
    run("--portable" in sys.argv)
