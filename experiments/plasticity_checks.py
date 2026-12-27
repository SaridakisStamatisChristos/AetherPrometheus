"""Recompute the probes and replay handoffs from archived genomes."""
from functools import lru_cache
import json
from random import Random
import sys
import unittest

from plasticity import ARMS, LIMITS, POP, founders, harvest, visit
from plasticity_campaign import probe, relay


class Checks(unittest.TestCase):
    def test_decisions_precede_feedback(self):
        for genes in founders(1):
            for m in range(2):
                for cue in range(3):
                    for food in range(2):
                        expected = int(genes[3*m+cue] == food)
                        for feedback in (0, 1):
                            self.assertEqual(visit(genes, m, cue, food, feedback)[2], expected)

    def test_reset(self):
        for g in founders(2):
            days = [(0, 1, 0), (1, 0, 1)]
            self.assertEqual(harvest(g, [days]*2), 2*harvest(g, [days]))

    def test_controls(self):
        for g in founders(3):
            for mode in ("erase", "noise"):
                for rate in probe(g, mode):
                    self.assertAlmostEqual(rate, .5, places=14)

    def test_unresponsive(self):
        pop = [[0]*30 for _ in range(POP)]
        self.assertEqual(relay(pop, 1), relay(pop, 1, True))


@lru_cache(maxsize=4096)
def exact(g):
    # Count histories by state, summing over cues instead of resources.
    counts = [[1, 0], [1, 0]]
    out = []
    for day in range(32):
        updated = [[0, 0], [0, 0]]
        hits = 0
        for side in range(2):
            for memory, paths in enumerate(counts[side]):
                for cue in range(2):
                    slot = 3*memory + cue
                    success = int(g[slot] ^ cue ^ side ^ (day >= 16) == 0)
                    updated[side][g[6+2*slot+success]] += paths
                    hits += success*paths
        counts = updated
        out.append(hits / (4 << day))
    return out


def replay(population, seed, cut=False, mix=False):
    """Run each history separately, optionally reassigning adults daily."""
    histories = []
    for side in (0, 1):
        rng = Random(f"handoff/{seed}")
        shuffle = Random(f"mix/{seed}")
        adults = []
        history = []
        for gen in range(11):
            newborns = [[g, 0] for g in population]
            rng.shuffle(newborns)
            hits = 0
            for _ in range(24):
                if mix:
                    shuffle.shuffle(adults)
                for i, child in enumerate(newborns):
                    food = rng.getrandbits(1)
                    if adults:
                        g, state = adults[i]
                        slot = state*3+2
                        pointer = 2*slot + int(g[slot] == food)
                        adults[i][1] = g[6+pointer]
                        cue = 2 if cut and gen == 5 else g[18+pointer]
                    else:
                        cue = food ^ side
                    g, state = child
                    slot = state*3 + cue
                    hit = int(g[slot] == food)
                    hits += hit
                    child[1] = g[6+2*slot+hit]
            score = 0
            for g, state in newborns:
                slot = state*3+2
                for hit in (0, 1):
                    mark = g[18+2*slot+hit]
                    if mark != 2:
                        score += 1 if (mark == g[slot]) == bool(hit) else -1
            history.append((score, hits))
            adults = newborns
        histories.append(history)
    return [[x, y, h+k] for (x, h), (y, k) in zip(*histories)]


def audit(path, start):
    with open(path) as log:
        rows = list(map(json.loads, log))
    assert [r["seed"] for r in rows] == list(range(start, start+64))
    for arm in ("start", *ARMS):
        mixed = 0
        for r in rows:
            seed = r["seed"]
            pop = r[arm]["genomes"]
            results = r[arm]["results"]
            assert len(pop) == POP
            if arm == "start":
                assert pop == founders(seed)
            for g in pop:
                assert len(g) == len(LIMITS)
                assert all(0 <= v < bound for v, bound in zip(g, LIMITS))
            curves = [exact(tuple(g)) for g in pop]
            assert results["normal"] == [sum(day)/POP for day in zip(*curves)]
            assert results["erase"] == [.5]*32
            assert len(results["noise"]) == 32
            assert all(abs(rate - .5) < 1e-14 for rate in results["noise"])
            assert results["relay"] == replay(pop, seed)
            assert results["cut"] == replay(pop, seed, cut=True)
            assert all(a == b for a, b, _ in results["cut"][5:])
            mixed += all(a > 0 > b for a, b, _ in replay(pop, seed, mix=True))
        print(arm, "verified", len(rows), "daily mixing retained", mixed)


if __name__ == "__main__":
    if len(sys.argv) == 3:
        audit(sys.argv[1], int(sys.argv[2]))
    else:
        unittest.main()
