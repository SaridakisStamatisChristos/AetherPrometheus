"""Independent register interpreter, information controls and contest accounting."""
import json
from operator import eq, lt, gt
import sys
import unittest

from passage import lifetime, weather
from passage_campaign import ARMS, COUNT, MODES, TEST, terrain


def replay(brain, trips, erase):
    cells, rules = brain
    ram = [0]*cells
    hits = work = 0
    actions = []
    for cue, lag, coin, food in trips:
        for location in [0]+[1]*lag+[2]:
            if erase:
                ram = [0]*cells
            bank = [1, cue if location == 0 else 2, location]+ram
            work += cells+len(rules)
            choice = coin
            for src, test, n, dst, v in rules:
                if (eq, lt, gt)[test](bank[src], n):
                    work += 1
                    val = v if v < 2 else bank[v-2] & 1
                    if dst == 0:
                        choice = val
                    else:
                        bank[dst+2] = val
            ram = bank[3:]
        actions.append(choice)
        hits += choice == food
    return hits, work, actions


class Checks(unittest.TestCase):
    def test_positive_control(self):
        # Copy cue at source, read at destination. Never seeded in evolution.
        brain = [1, [[2, 0, 0, 1, 3], [2, 0, 2, 0, 5]]]
        trips = [(v, 13, 0, v) for v in (0, 1)*8]
        self.assertEqual(lifetime(brain, trips)[0], 16)
        self.assertEqual(lifetime(brain, trips, True)[0], 8)
        self.assertEqual(lifetime(brain, trips), replay(brain, trips, False))

    def test_hidden_target(self):
        trips = weather("test", 100)
        changed = [(c, d, f, 1-y) for c, d, f, y in trips]
        brain = [1, [[1, 0, 0, 1, 1], [3, 0, 1, 0, 0]]]
        self.assertEqual(lifetime(brain, trips)[1:], lifetime(brain, changed)[1:])

    def test_no_cue_leak(self):
        for arm in ("absent", "invert", "switch", "noise", "long"):
            self.assertEqual([x[2:] for x in terrain(3, arm)],
                             [x[2:] for x in terrain(3, "normal")])


def audit(path, base, size):
    with open(path) as log:
        rows = list(map(json.loads, log))
    assert [r["seed"] for r in rows] == list(range(base, base+COUNT))
    for i, row in enumerate(rows):
        seed = row["seed"]
        assert row["copy"] == (base >= 1130000)
        for mode in MODES:
            pop = row[mode]["pop"]
            assert len(pop) == size
            for arm in ARMS:
                trips = terrain(seed, arm)
                records = [replay(g, trips, mode == "reactive" or arm == "erase") for g in pop]
                assert row[mode]["scores"][arm] == [sum(x[k] for x in records) for k in (0, 1)]
            if mode == "reactive":
                assert row[mode]["scores"]["normal"] == row[mode]["scores"]["erase"]
        trips = weather(f"contest/{seed}", TEST)
        shares = [0]*3
        for a, b in zip(row["persistent"]["pop"], rows[(i+1)%COUNT]["reactive"]["pop"]):
            first = replay(a, trips, False)[2]
            second = replay(b, trips, True)[2]
            for x, y, (_, _, _, target) in zip(first, second, trips):
                shares[0] += (x == target)*(1+(y != target))
                shares[1] += (y == target)*(1+(x != target))
                shares[2] += 2*(x == y != target)
        assert shares == row["contest"] and sum(shares) == 2*size*TEST
    print("Replayed", path, size*COUNT*len(MODES)*len(ARMS), "evaluations")


if __name__ == "__main__":
    if len(sys.argv) == 4:
        audit(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
    else:
        unittest.main()
