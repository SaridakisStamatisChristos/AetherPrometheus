"""Independent replay, historical interventions and an ideal isolated baseline."""
import json
from random import Random
import sys
import unittest

from inheritance import BLANK, DEPTH, LIMITS, POP, SITES, VISITS, lifetime, terrain
from inheritance_campaign import ARMS, MAPS, trace


class Checks(unittest.TestCase):
    def test_expiry(self):
        old = [1]*SITES
        fresh, hits = lifetime([0]*12, old, [1]*SITES, [0])
        self.assertEqual((fresh, hits), ([0]*SITES, 0))
        self.assertEqual(old, [1]*SITES)

    def test_no_hidden_food(self):
        for i in range(12):
            g = [0]*12
            g[i] = 1
            self.assertEqual(lifetime(g, [BLANK]*SITES, [0]*SITES, [0]),
                             lifetime(g, [BLANK]*SITES, [0]+[1]*(SITES-1), [0]))

    def test_cut(self):
        pop = [[0, 1, 0, 0, 1, 2, 1, 0, 0, 1, 1, 0]]*POP
        broken = trace(pop, 10, 1, "break")
        self.assertEqual(broken[:8], trace(pop, 10, 1, "intact")[:8])
        self.assertEqual(broken[8], trace(pop, 10, 1, "alone")[8])


def replay(pop, seed, trial, arm, omit=None):
    key = f"test/{seed}/{trial}"
    food, schedule = terrain(key)
    rng = Random(key)
    ledger = [BLANK]*SITES
    history = set()
    rows = []
    for t, sampled in enumerate(schedule):
        if arm == "alone" or (arm == "break" and t == 8):
            ledger = [BLANK]*SITES
            history.clear()
        if arm == "shuffle":
            rng.shuffle(ledger)
        g = pop[rng.randrange(POP) if arm == "mixed" else trial]
        scores = [0]*4
        for site, m in enumerate(ledger):
            ok = int(g[m] == food[site])
            scores[1] += ok
            if site in sampled and t != omit:
                scores[0] += ok
                ledger[site] = g[6:][2*m + ok]
            else:
                ledger[site] = g[3:6][m]
                if site in history:
                    scores[2] += 1
                    scores[3] += ok
        if t != omit:
            history.update(sampled)
        rows.append(scores)
    return rows


def audit(path, base):
    with open(path) as log:
        rows = list(map(json.loads, log))
    assert [r["seed"] for r in rows] == list(range(base, base+64))
    multiple = beats = 0
    for r in rows:
        for name in ("pop", "drift"):
            assert len(r[name]) == POP
            for g in r[name]:
                assert len(g) == len(LIMITS)
                assert all(0 <= a < b for a, b in zip(g, LIMITS))
        for arm in ARMS:
            pop = r["drift" if arm == "drift" else "pop"]
            trials = [replay(pop, r["seed"], k, arm) for k in range(MAPS)]
            assert r["results"][arm] == [[sum(v) for v in zip(*day)] for day in zip(*trials)]
            if arm == "intact":
                for k, run in enumerate(trials):
                    final = run[-1][1]
                    # Suppress visits but retain the normal unvisited reissue rule.
                    losses = [final - replay(pop, r["seed"], k, arm, t)[-1][1]
                              for t in range(DEPTH-1)]
                    multiple += sum(x > 0 for x in losses) >= 2
                    beats += final > VISITS + (SITES-VISITS)/2
    print(len(rows)*MAPS, "maps verified,", multiple, "with multiple contributing cohorts,",
          beats, "above perfect isolated recall expectation")


if __name__ == "__main__":
    if len(sys.argv) == 3:
        audit(sys.argv[1], int(sys.argv[2]))
    else:
        unittest.main()
