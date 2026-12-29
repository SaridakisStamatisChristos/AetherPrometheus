"""Reconcile each participant's goods, freight and sanctions daily."""
import json
import sys
import unittest

from institutions import LIMITS, MODES, N, schedule, season
from institutions_campaign import ARMS, COHORTS, DAYS, evaluate


class Checks(unittest.TestCase):
    def setUp(self):
        self.pop = [[0]*6 + [1]*6 + [1]*12 + [2]*3 + [0]*3 for _ in range(N)]
        self.day = [(list(range(0, N, 2)), list(range(1, N, 2)), [True]*N)]

    def test_sanction(self):
        self.pop[0][-1] = 1
        e, s, _ = season(self.pop, self.day)
        self.assertEqual(e, [8, 6]+[9]*(N-2))
        self.assertEqual(s, [N, N, N, N, N, 1])

    def test_veto(self):
        self.pop[1][12] = 0
        e, _, _ = season(self.pop, self.day)
        self.assertEqual(e[:2], [0, 0])

    def test_inheritance(self):
        _, _, legacy = season(self.pop, self.day)
        for g in self.pop:
            g[12:21] = [0]*9
        self.assertEqual(season(self.pop, self.day, "reset", legacy)[0], [0]*N)
        self.assertEqual(season(self.pop, self.day, "full", legacy)[0], [9]*N)

    def test_no_private_carryover(self):
        days = list(schedule("a", DAYS))
        _, _, legacy = season(self.pop, days)
        self.assertEqual(season(self.pop, days, "reset", legacy), season(self.pop, days))


class Ledger:
    def __init__(self):
        self.day = 0

    def __call__(self, peers, parcels, fines, stocks, energy, rain, links):
        if self.day % DAYS == 0:
            self.old = [[0, 0] for _ in peers]
            self.energy = [0]*N
        for i, j in enumerate(peers):
            assert links[i] == -1 or (links[i] == j and links[j] == i)
            if j < 0:
                assert parcels[i] == -1 and not fines[i]
            else:
                assert peers[j] == i and j%2 != i%2
            incoming = -1 if j < 0 else parcels[j]
            cost = int(parcels[i] >= 0) + fines[i] + (3*fines[j] if j >= 0 else 0)
            gain = energy[i]-self.energy[i]+cost
            assert gain in (0, 10)
            assert min(stocks[i]) >= 0
            production = [stocks[i][k]-self.old[i][k]+gain//10+
                          (parcels[i] == k)-(incoming == k) for k in range(2)]
            assert (production[i%2], production[1-i%2]) in ((1+rain[i], 0), (0, 1))
        self.old = [s.copy() for s in stocks]
        self.energy = energy.copy()
        self.day += 1


def audit(path, base):
    with open(path) as log:
        rows = list(map(json.loads, log))
    assert [r["seed"] for r in rows] == list(range(base, base+64))
    ledger = Ledger()
    for r in rows:
        for mode in MODES:
            pop = r[mode]["pop"]
            assert len(pop) == N
            for g in pop:
                assert len(g) == len(LIMITS)
                assert all(0 <= v < n for v, n in zip(g, LIMITS))
            tests = r[mode]["tests"]
            assert set(tests) == (set(ARMS) if mode == "full" else {mode})
            for arm, expected in tests.items():
                actual = evaluate(pop, r["seed"], arm, ledger)
                assert json.loads(json.dumps(actual)) == expected
                assert len(expected) == COHORTS
                for e, (meals, sent, mutual, active, renewed, fines), _ in expected:
                    assert sum(e) == meals*10-sent-4*fines
                    assert mutual <= sent <= active and renewed <= active
    print("Replayed", ledger.day*N, "agent-days")


if __name__ == "__main__":
    if len(sys.argv) == 3:
        audit(sys.argv[1], int(sys.argv[2]))
    else:
        unittest.main()
