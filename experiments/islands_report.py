"""Paired comparisons. One entire four-island simulation is a replicate."""
from json import loads
from math import comb
from statistics import mean
import sys

NAMES = ("full", "fixed", "no-copy", "asexual", "pooled", "drift", "moving")
SCALE = 64*128*4


def load(path):
    with open(path) as log:
        rows = [loads(line) for line in log]
    assert [(r["mode"], r["seed"]) for r in rows] == [
        (mode, b+i) for mode in range(7) for b in (171000, 172000) for i in range(24)]
    for r in rows:
        assert r["generation"] == 120
        assert 1 <= r["primary"] <= r["founders"] <= 64
        assert 1 <= r["recent"] <= 64
        assert 0 <= r["cross"] <= 7680 and 0 <= r["dup"] <= 7680
        if r["mode"] != 4:
            assert r["primary"] >= 4 and r["recent"] >= 4
        if r["mode"] == 3:
            assert not r["cross"] and r["primary"] == r["founders"]
        for stage in ("before", "stay", "flip", "fresh"):
            home, inverse, novel, rate, divergent, effect = r[stage]
            assert all(-8192 <= n <= SCALE*10 for n in (home, inverse, novel))
            assert 0 <= rate <= 6400 and 0 <= effect <= divergent <= 64
            if r["mode"] == 1:
                assert rate == 70*64
            if r["mode"] == 2:
                assert not r["dup"] and not divergent
    return rows


def gain(r):
    return (r["flip"][1]-r["stay"][1])/SCALE


def compare(name, differences):
    wins = sum(d > 0 for d in differences)
    losses = sum(d < 0 for d in differences)
    n = wins+losses
    tail = sum(comb(n, k) for k in range(min(wins, losses)+1))
    print(name, round(mean(differences), 5), "wins", wins, "losses", losses,
          "ties", 24-n, "p", round(min(1, 2*tail/2**n), 9))


def summarize(rows, base):
    print("Panel", base)
    groups = [[r for r in rows if r["mode"] == m and base <= r["seed"] < base+24]
              for m in range(7)]
    print("mode home reversed novel rate% stay-reversed flip-reversed fresh-reversed gain founders primary recent cross dup divergent effect")
    for mode, group in zip(NAMES, groups):
        metrics = [[*(v/SCALE for v in r["before"][:3]), r["before"][3]/64,
                    r["stay"][1]/SCALE, r["flip"][1]/SCALE, r["fresh"][1]/SCALE, gain(r),
                    *(r[k] for k in ("founders", "primary", "recent", "cross", "dup")),
                    *r["before"][4:]] for r in group]
        print(mode, *(round(mean(col), 5) for col in zip(*metrics)))
    for name, group in zip(NAMES, groups):
        compare("experienced minus fresh "+name, [(r["flip"][1]-r["fresh"][1])/SCALE for r in group])
    compare("full response", [gain(r) for r in groups[0]])
    for name, group in zip(NAMES[1:], groups[1:]):
        compare("response full minus "+name, [gain(a)-gain(b) for a, b in zip(groups[0], group)])
    compare("home full minus drift", [(a["before"][0]-b["before"][0])/SCALE
                                      for a, b in zip(groups[0], groups[5])])


if __name__ == "__main__":
    data = load(sys.argv[1])
    for start in (171000, 172000):
        summarize(data, start)
