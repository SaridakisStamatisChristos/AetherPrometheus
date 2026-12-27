"""Replay with individually tracked stone positions and placement times."""
import json
from random import Random
import sys
import unittest

from technology import LIMITS, POP, SITES, act, landscape, play
from technology_campaign import ARMS, MAPS


class Checks(unittest.TestCase):
    def test_move_after_harvest(self):
        g = [0]*30
        g[11] = 1
        stones = [0, 0, 3]
        self.assertEqual(act(g, 0, stones, (0, 2)), (0, 1))
        self.assertEqual(act(g, 0, stones, (0, 2)), (1, 0))

    def test_blocked_feedback(self):
        g = [0]*30
        g[11] = 1
        for side in range(2):
            stones = [0, 0, 3]
            self.assertEqual(act(g, 0, stones, (side, 4)), (0, 1))
            self.assertEqual(stones, [1, 0, 2])

    def test_reset(self):
        for i in range(8):
            world = landscape(i)
            rng = Random(i)
            g = [rng.randrange(n) for n in LIMITS]
            self.assertEqual([r[0] for r in play([g], world, "reset")],
                             [r[0] for r in play([g], world, "locked")])


def empty():
    return [[(2, -1)]*3 for _ in range(SITES)]


def replay(row, trial, arm, counts):
    key = f"stone-test/{row['seed']}/{trial}"
    sites, days = landscape(key)
    rng = Random(key)
    blocks = empty()
    pop = row["drift" if arm == "drift" else "pop"]
    used = set()
    for t, visits in enumerate(days):
        assert len(set(visits)) == len(visits) == 8
        if arm == "reset" or (arm == "quake" and t == 8):
            blocks = empty()
        if arm == "shuffle":
            rng.shuffle(blocks)
        genes = rng.choice(pop) if arm == "mixed" else pop[trial]
        hits = moves = support = multi = 0
        for j, i in enumerate(visits):
            role = {"first": 0, "second": 1}.get(arm, j%2)
            g = genes[15*role:15*role+15]
            positions = [p for p, _ in blocks[i]]
            a, b = positions.count(0), positions.count(1)
            side = g[1 if arm == "blind" or a == b else 2 if a > b else 0]
            other = 1-side
            food, height = sites[i]
            stack = positions.count(side)
            ok = side == food and stack >= height-1
            hits += ok
            if ok and height > 1:
                times = tuple(stamp for p, stamp in blocks[i] if p == side)
                assert len(set(times)) == len(times) and all(0 <= x < t for x in times)
                support += 1
                multi += height >= 3
                if arm == "intact":
                    token = (i, side, times)
                    counts[0] += token in used
                    used.add(token)
            if arm == "intact" and height == 1:
                counts[1] += ok
                counts[2] += g[1] == food
                counts[3] += 1
            if arm == "locked" or (arm == "freeze" and t >= 8):
                continue
            base = 11 if stack < height-1 else 7 if ok else 3
            code = g[base + (0 if arm == "blind" else stack)]
            if code:
                src = [2, 2, side, other, side, other][code-1]
                dst = [side, other, 2, 2, other, side][code-1]
                if src in positions:
                    blocks[i][positions.index(src)] = (dst, t)
                    moves += 1
        assert [hits, moves, support, multi] == row["results"][arm][trial][t]


def audit(path, base):
    counts = [0]*4
    with open(path) as log:
        rows = list(map(json.loads, log))
    assert [r["seed"] for r in rows] == list(range(base, base+64))
    for row in rows:
        for name in ("pop", "drift"):
            assert len(row[name]) == POP
            for g in row[name]:
                assert len(g) == len(LIMITS)
                assert all(0 <= v < n for v, n in zip(g, LIMITS))
        assert set(row["results"]) == set(ARMS)
        for arm in ARMS:
            assert len(row["results"][arm]) == MAPS
            for k in range(MAPS):
                assert len(row["results"][arm][k]) == 16
                replay(row, k, arm, counts)
    print("repeat harvests, ground-level actual, hidden, total", counts)


if __name__ == "__main__":
    if len(sys.argv) == 3:
        audit(sys.argv[1], int(sys.argv[2]))
    else:
        unittest.main()
