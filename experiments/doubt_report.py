"""Summarize paired population contrasts in the frozen v22 audit log."""
import json
import sys
from math import comb
from statistics import mean
from doubt import COUNT, MODES, SIZE
from doubt_campaign import BASES


def contrast(label, values):
    wins = sum(d > 0 for d in values)
    n = sum(d != 0 for d in values)
    tail = sum(comb(n, k) for k in range(min(wins, n-wins)+1))
    print(f"{label:23} {mean(values):+.5f} wins {wins} losses {n-wins} "
          f"ties {COUNT-n} two-sided p {min(1, 2*tail/2**n):.5g}")


def report(records, base):
    panel = {mode: [records[base+i, mode] for i in range(COUNT)] for mode in MODES}
    print("Panel", base, "purchase, follow, accuracy, energy")
    for mode, rows in panel.items():
        for arm in rows[0]["scores"] if mode == "changing" else ["normal"]:
            trips = 192 if arm in ("low", "high") else 512
            print(mode, arm, *(round(mean(r["scores"][arm][i] for r in rows)/(SIZE*trips), 5)
                               for i in range(4)))
    rows = panel["changing"]
    for arm in ("reset", "sham", "deny", "reactive", "stable"):
        other = panel.get(arm, rows)
        key = "normal" if arm in panel else arm
        contrast("energy vs "+arm, [(a["scores"]["normal"][3]-b["scores"][key][3])/(SIZE*512)
                                    for a, b in zip(rows, other)])
    contrast("low minus high buys", [(r["scores"]["low"][0]-r["scores"]["high"][0])/(SIZE*192)
                                     for r in rows])
    for lag in (0, 1, 4):
        for errors in (1, 4):
            for i, label in enumerate(("buy", "follow")):
                contrast(f"{label} errors {errors} lag {lag}",
                         [(r["histories"][f"{lag}/{errors}"][i]-r["histories"][f"{lag}/0"][i])
                          / (SIZE*256) for r in rows])


if __name__ == "__main__":
    with open(sys.argv[1]) as log:
        records = list(map(json.loads, log))
    assert [(r["seed"], r["mode"]) for r in records] == [
        (b+i, m) for b in BASES for i in range(COUNT) for m in MODES]
    for base in BASES:
        report({(r["seed"], r["mode"]): r for r in records}, base)
