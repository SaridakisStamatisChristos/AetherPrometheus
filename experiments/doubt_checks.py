"""Contract checks and independent table interpreter for the v22 log."""
import json
import sys
import unittest
from collections import Counter
from random import Random
from doubt import COUNT, SIZE, MODES, cycle, fitness, founder, mutate, replay, weather
from doubt_campaign import BASES, TEST
from doubt_report import contrast


class Contracts(unittest.TestCase):
    def test_blind_purchase(self):
        for seed in range(32):
            g = founder(Random(seed), 4)
            for cue in (0, 1):
                rows = list(next(replay(g, [(cue, s, t, b)]))
                            for s in (0, 1) for t in (0, 1) for b in (0, 1))
                self.assertEqual(len({x[0] for x in rows}), 1)
                if not rows[0][0]:
                    self.assertEqual(len({x[1] for x in rows}), 1)
                for i in (0, 4):
                    self.assertEqual(len({x[1] for x in rows[i:i+4]}), 1)

    def test_payoff_and_reset(self):
        trips = weather("contract", cycle())
        for states in (1, 4):
            rng = Random(states)
            brain = founder(rng, states)
            for _ in range(50):
                old = json.dumps(brain)
                child = mutate(brain, rng)
                self.assertEqual(old, json.dumps(brain))
                brain = child
                rows = list(replay(brain, trips))
                self.assertEqual(fitness(brain, trips), sum(10*h-2*b for b, _, h, _ in rows))
                self.assertEqual(list(replay(brain, trips, "reset")),
                                 [next(replay(brain, [t])) for t in trips])
                if states == 1:
                    self.assertEqual(rows, list(replay(brain, trips, "sham")))

    def test_phase(self):
        self.assertEqual(len(TEST), 512)
        self.assertEqual(TEST.count(50), 192)
        self.assertEqual(TEST.count(96), 192)
        self.assertEqual(cycle(2, 1), [96, 96, 73, 50, 50, 73])


def trace(g, trips, arm="normal"):
    state = 0
    for cue, reading, food, dummy in trips:
        buy, skip, left, right, *links = g[state*2+cue]
        if arm == "deny":
            buy = 0
        branch = (1+reading)*buy
        choice = (skip, left, right)[branch]
        meal = int(food == choice)
        outcome = dummy if arm == "sham" else meal
        state = links[branch*2:branch*2+2][outcome] if arm != "reset" else 0
        yield buy, int(cue == choice), meal, 10*meal-2*buy


def audit(record):
    seed, mode, pop = (record[k] for k in ("seed", "mode", "pop"))
    assert len(pop) == SIZE
    counts = Counter(tuple(map(tuple, g)) for g in pop)
    for g in counts:
        assert len(g) == MODES[mode]*2
        for row in g:
            assert len(row) == 10 and set(row[:4]) <= {0, 1}
            assert set(row[4:]) <= set(range(MODES[mode]))
    rates = dict(abrupt=cycle(32, 0)*8, slow=cycle(48, 16)*4,
                 good=[96]*512, noise=[50]*512)
    for arm in ["normal", "reset", "sham", "deny", "high", "low", *rates]:
        trips = weather(f"test/{seed}", rates.get(arm, TEST))
        select = {"high": 96, "low": 50}.get(arm)
        sums = [0]*4
        for g, n in counts.items():
            results = trace(g, trips, arm)
            if select:
                results = [r for p, r in zip(TEST, results) if p == select]
            for i, values in enumerate(zip(*results)):
                sums[i] += n*sum(values)
        assert sums == record["scores"][arm], (seed, mode, arm)
    if mode == "reactive":
        assert record["scores"]["normal"] == record["scores"]["reset"]
        assert record["scores"]["normal"] == record["scores"]["sham"]


def matched(seed, pop):
    """Compare purchases after exactly matching the preceding observed trip."""
    rng = Random(f"matched/{seed}")
    counts = Counter(tuple(map(tuple, g)) for g in pop)
    delta = eligible = 0
    for _ in range(128):
        trips = weather(rng.getrandbits(64), [96]*9)
        bad = rng.sample(range(8), 4)
        histories = [[(c, s, c ^ (i in errors), b) for i, (c, s, _, b) in enumerate(trips)]
                     for errors in ([], bad)]
        for g, n in counts.items():
            a, b = [list(trace(g, h+[(0, 0, 0, 0)])) for h in histories]
            # With equal cues, equal following implies equal choice.
            if a[-2] == b[-2]:
                eligible += 2*n
                delta += n*(b[-1][0]-a[-1][0])
                for sign, h in zip((-1, 1), histories):
                    delta += sign*n*list(trace(g, h+[(1, 0, 0, 0)]))[-1][0]
    return delta/eligible


def reflex(seed):
    buy = energy = 0
    for cue, sample, target, _ in weather(f"test/{seed}", TEST):
        meal = (sample if buy else cue) == target
        energy += 10*meal - 2*buy
        buy = int(not meal)
    return energy/len(TEST)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        unittest.main()
    else:
        with open(sys.argv[1]) as log:
            records = list(map(json.loads, log))
        assert [(r["seed"], r["mode"]) for r in records] == [
            (base+i, m) for base in BASES for i in range(COUNT) for m in MODES]
        for r in records:
            audit(r)
        for base in BASES:
            rows = [r for r in records if r["mode"] == "changing" and base <= r["seed"] < base+COUNT]
            print("Panel", base)
            contrast("energy vs reflex", [r["scores"]["normal"][3]/(512*SIZE)-reflex(r["seed"])
                                          for r in rows])
            contrast("matched buy change", [matched(r["seed"], r["pop"]) for r in rows])
