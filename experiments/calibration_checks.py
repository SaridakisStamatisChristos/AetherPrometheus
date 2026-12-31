"""Contract tests and an independent interpreter for every campaign record."""
import json
import sys
import unittest
from collections import Counter
from multiprocessing import Pool
from random import Random
from calibration import SIZE, TRAIN, NOVEL, fitness, founder, mutate, price, step, world
from calibration_campaign import ARMS, evaluate, switches, tests
from calibration_report import load, scan
from calibration_transfer import exact


def reference(g, s, wiring, route, noise, arm, split):
    if arm == "reset":
        s = 0
    op, silent, zero, one = g[s][:4]
    paid = op > 0 and arm != "deny"
    saved = silent
    if paid:
        pulse = noise if arm == "sham" else wiring[op-1]
        saved = one if bool(pulse) != (arm == "invert") else zero
    node = saved
    for x in route:
        node = g[node][4:8][x]
    end, output = g[node][-2:]
    return paid, output, saved if split else end


def replay(g, days, arm, split, fee):
    s = cost = meals = 0
    for code, path, goal, coin in days:
        side = 0
        for x in path:
            side ^= code[x]
        assert side == goal
        paid, out, s = reference(g, s, code, path, coin, arm, split)
        cost += paid
        meals += out == side
    return cost, meals, meals*10-cost*fee


def recovery(g, cases, split):
    totals = [0]*10
    for code, routes in cases:
        state = 0
        for i, p in enumerate(routes):
            if i == 16:
                for x in range(4):
                    out = reference(g, state, code, [x], 0, "deny", split)[1]
                    totals[int(out != code[x])] += 1
            wiring = code if i < 16 else tuple(1-v for v in code)
            paid, out, state = reference(g, state, wiring, p, 0, "normal", split)
            if i >= 16:
                k = sum(i >= j for j in (17, 20, 24))
                totals[k+2] += out == wiring[p[0]]
                totals[k+6] += paid
    return totals


def audit(r):
    seed, mode = r["seed"], r["mode"]
    split = mode.startswith("split")
    assert len(r["pop"]) == SIZE
    tally = Counter(tuple(map(tuple, g)) for g in r["pop"])
    cases = list(switches(seed))
    records = {arm: tests(seed, arm) for arm in ARMS}
    totals = {arm: [0]*3 for arm in ARMS}
    transfer = [0]*10
    for g, n in tally.items():
        assert g and (mode != "fixed" or len(g) == 4)
        for row in g:
            assert len(row) == 10 and row[0] in range(5) and row[-1] in (0, 1)
            assert all(x in range(len(g)) for x in row[1:-1])
        for arm, days in records.items():
            for i, value in enumerate(replay(g, days, arm, split, price(mode))):
                totals[arm][i] += n*value
        for i, value in enumerate(recovery(g, cases, split)):
            transfer[i] += n*value
    assert totals == r["scores"] and transfer == r["transfer"], (seed, mode)
    return len(r["pop"])*len(ARMS)


class Contracts(unittest.TestCase):
    def test_graph_and_scanner(self):
        for code in TRAIN+NOVEL:
            g = [[0]*4+[side ^ bit for bit in code]+[0, side] for side in range(2)]
            self.assertTrue(exact(g, 0, code))
            self.assertFalse(exact(g, 1, code))
            g[0][4] ^= 1
            self.assertFalse(exact(g, 0, code))
            days = [(code, (i,), code[i], 0) for i in range(4)]
            self.assertEqual(scan(days, .25), 9.75)

    def test_blindness(self):
        rng = Random(25)
        for _ in range(32):
            g = founder(rng)
            for s in range(len(g)):
                for path in ((0,), (2, 1, 3)):
                    self.assertEqual(len({step(g, s, c, path, 0, "deny") for c in TRAIN+NOVEL}), 1)
                    self.assertEqual(len({step(g, s, c, path, 1, "sham") for c in TRAIN+NOVEL}), 1)
                self.assertEqual({step(g, s, c, (x,), 0)[0] for c in TRAIN+NOVEL
                                  for x in range(4)}, {g[s][0]})

    def test_holdout(self):
        self.assertFalse(set(TRAIN) & set(NOVEL))
        for arm in ARMS:
            for code, path, _, _ in tests(25, arm):
                self.assertIn(code, NOVEL if arm.startswith("novel") else TRAIN)
                self.assertIn(len(path), (5,) if arm.endswith("long") else (1, 2, 3))

    def test_mutation_and_payoff(self):
        rng = Random(25)
        g = founder(rng)
        days = world("check", TRAIN)
        for i in range(50):
            before = json.dumps(g)
            child = mutate(g, rng, True)
            self.assertEqual(json.dumps(g), before)
            g = child
            for split in (False, True):
                for fee in (2, .25):
                    for arm in ("normal", "sham"):
                        expected = replay(g, days, arm, split, fee)
                        self.assertEqual(evaluate(g, days, arm, split, fee), expected)
                        self.assertEqual(fitness(g, days, arm, split, fee), expected[2])


if __name__ == "__main__":
    if len(sys.argv) == 1:
        unittest.main()
    else:
        with Pool(4) as pool:
            print("Audited trajectories", sum(pool.imap(audit, load(sys.argv[1]).values())))
