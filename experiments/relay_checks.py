"""Audit via signed path counts, independent of the product graph search."""
import json
import sys
import unittest
from collections import Counter
from itertools import product
from random import Random
from relay import BASES, SIZE, TRAIN, fitness, founder, mutate, run
from relay_campaign import ARMS, DEPTHS, hits, witness
from relay_report import load


def audit_one(g, arm):
    # At each state keep the excess of left over right targets.
    n = len(g)-2
    signed = [0]*n
    for level, driver in product(range(2), repeat=2):
        op, low, high = g[level]
        changed = arm != "deny" and op == driver+1
        reading = level != changed
        if arm == "invert" and op:
            reading = not reading
        s = 0 if arm == "reset" else (high if reading else low)
        if arm != "independent":
            signed[s] += 1-2*driver
    total = 8 if arm == "independent" else 4
    first = None
    counts = []
    # Every reachable state has a simple path of length <= n-1. Agreement
    # through n also checks every outgoing edge from every such state.
    limit = max(n, max(DEPTHS)) if arm == "normal" else max(DEPTHS)
    for depth in range(limit+1):
        gap = sum(x*(1-2*row[0]) for x, row in zip(signed, g[2:]))
        if gap != total and first is None:
            first = depth
        if depth in DEPTHS:
            counts.append((total+gap)//2)
        nxt = [0]*n
        for x, (_, straight, cross) in zip(signed, g[2:]):
            nxt[straight] += x
            nxt[cross] -= x
        signed = nxt
        total *= 2
    return counts, first


def audit(r):
    assert len(r["pop"]) == len(r["failures"]) == SIZE
    counts = Counter(tuple(map(tuple, g)) for g in r["pop"])
    failures = {}
    totals = {a: [0]*len(DEPTHS) for a in ARMS}
    for g, number in counts.items():
        n = len(g)-2
        assert n > 0 and (r["mode"] != "fixed" or n == 4)
        for i, (op, lo, hi) in enumerate(g):
            assert op in range(3 if i < 2 else 2) and lo in range(n) and hi in range(n)
        for arm in ARMS:
            values, first = audit_one(g, arm)
            if arm == "normal":
                failures[g] = first
            for j, value in enumerate(values):
                totals[arm][j] += number*value
    assert totals == r["scores"]
    for brain, w in zip(r["pop"], r["failures"]):
        depth = failures[tuple(map(tuple, brain))]
        if w is None:
            assert depth is None
        else:
            x, d, path = w
            assert len(path) == depth and set(path) <= {"0", "1"}
            assert x in (0, 1) and d in (0, 1)
            assert run(brain, x, d, map(int, path))[1] != d ^ (path.count("1") % 2)


def examples(data):
    cases = {}
    for (seed, mode), r in data.items():
        if mode != "variable" or seed < BASES[1]:
            continue
        for i, (g, w) in enumerate(zip(r["pop"], r["failures"])):
            if w is not None and len(w[2]) <= 3:
                continue
            key = "universal" if w is None else "overfit"
            if key in cases:
                continue
            cases[key] = dict(seed=seed, index=i, controller=g, failure=w)
            if len(cases) == 2:
                return cases
    raise AssertionError("Missing comparison case")


class Contracts(unittest.TestCase):
    def test_exact_lookup(self):
        # Memorize (level, response to flipping gate zero, complete route).
        table = {(x, x ^ (d == 0), p): y for x, d, p, y in TRAIN}
        self.assertEqual(len(table), 60)
        for length in range(6):
            correct = 0
            for x, d in product(range(2), repeat=2):
                for p in product(range(2), repeat=length):
                    guess = table.get((x, x ^ (d == 0), p), 0)
                    correct += guess == (d ^ (sum(p) % 2))
            self.assertEqual(correct, (4 if length < 4 else 2)*2**length)

    def test_minimal_solution(self):
        g = [[1, 1, 0], [1, 0, 1], [0, 0, 1], [1, 1, 0]]
        self.assertIsNone(witness(g))
        self.assertEqual(fitness(g, TRAIN), 8*len(TRAIN))
        for arm in ("deny", "reset", "independent"):
            self.assertEqual(hits(g, arm)[-1], (4 if arm == "independent" else 2)*2**32)

    def test_mutation_and_counts(self):
        rng = Random(24)
        g = founder(rng)
        sizes = set()
        for _ in range(80):
            before = json.dumps(g)
            child = mutate(g, rng, True)
            self.assertEqual(json.dumps(g), before)
            g = child
            sizes.add(len(g))
            for arm in ARMS:
                counts, first = audit_one(g, arm)
                self.assertEqual(hits(g, arm), counts)
                if arm == "normal":
                    w = witness(g)
                    self.assertEqual(first, None if w is None else len(w[2]))
                actual = 0
                for x, d in product(range(2), repeat=2):
                    for path in product(range(2), repeat=4):
                        choice = run(g, x, d, path, arm)[1]
                        for target in range(2) if arm == "independent" else (d,):
                            actual += choice == (target ^ (sum(path) % 2))
                self.assertEqual(actual, counts[4])
        self.assertGreater(len(sizes), 1)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        unittest.main()
    else:
        data = load(sys.argv[1])
        for record in data.values():
            audit(record)
        print(json.dumps(examples(data), indent=2))
