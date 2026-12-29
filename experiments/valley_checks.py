"""Accounting and counterfactual checks for the valley campaign."""
import json
import sys
import unittest

from valley import ARMS, CAP, CONTACT, DAYS, LIMITS, PRESSURES, simulate
from valley_campaign import COUNT, summary


def reconcile(before, delta, agents, fields, counts, works):
    assert all(0 <= v <= 16 for f in fields for v in f)
    assert all(0 <= w <= 2 for w in works)
    assert len({a["id"] for a in agents}) == len(agents)
    actual = [0]*4
    balance = [sum(f[0] for f in fields), sum(f[1] for f in fields), 0]
    for a in agents:
        assert min(a["goods"]) >= 0 and a["energy"] > 0 and 0 <= a["age"] < 64
        if not a["age"]:
            assert a["goods"] == [0, 0] and a["energy"] == 32 and a["receipt"] == 0
        actual[a["place"]] += 1
        balance[0] += a["goods"][0]
        balance[1] += a["goods"][1]
        balance[2] += a["energy"]
    assert actual == counts and max(counts) <= CAP
    assert balance == [a+b for a, b in zip(before, delta)]


def validate(trace, arm):
    assert len(trace) == DAYS
    start = 24
    for t, (end, meals, sent, swaps, moves, builds, births, deaths,
            shocks, east, away) in enumerate(trace):
        assert end == start + births - deaths
        assert meals <= start and swaps*2 <= sent <= start
        assert east <= end and away <= end
        if t < CONTACT or arm == "border":
            assert away == 0
        if arm == "closed" or (arm == "embargo" and t >= DAYS//2):
            assert sent == 0
        if arm == "dry":
            assert builds == 0
        if arm == "calm":
            assert shocks == 0
        start = end


class Checks(unittest.TestCase):
    def test_interventions(self):
        for arm in ARMS:
            validate(simulate(23, 50, arm, reconcile), arm)

    def test_no_ramp_at_zero(self):
        self.assertEqual(simulate(5, 0, "ramp"), simulate(5, 0, "open"))

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            simulate(5, 50, "unknown")

    def test_founder_policy(self):
        from valley import founder
        from random import Random
        assert len(founder(0, Random(0))["g"]) == len(LIMITS)


def audit(path, base):
    with open(path) as log:
        rows = list(map(json.loads, log))
    assert [(r["seed"], r["pressure"]) for r in rows] == [
        (s, p) for s in range(base, base+COUNT) for p in PRESSURES]
    for row in rows:
        assert set(row["arms"]) == set(ARMS)
        runs = {}
        for arm in ARMS:
            trace = simulate(row["seed"], row["pressure"], arm, reconcile)
            validate(trace, arm)
            assert summary(trace) == row["arms"][arm]
            runs[arm] = trace
        assert runs["embargo"][:DAYS//2] == runs["open"][:DAYS//2]
        assert runs["border"][:CONTACT] == runs["open"][:CONTACT]
    print("Verified", len(rows)*len(ARMS), "worlds")


if __name__ == "__main__":
    if len(sys.argv) == 3:
        audit(sys.argv[1], int(sys.argv[2]))
    else:
        unittest.main()
