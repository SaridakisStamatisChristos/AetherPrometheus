"""Contract tests and a separate interpreter for stored gate experiments."""
import sys
import unittest
from collections import Counter
from random import Random
from gates import SIZE, STATES, downstream, fitness, founder, mutate, periodic, replay, river
from gates_campaign import ARMS, HAZARDS, LENGTH, counterfactual
from gates_report import isolated, load


def reference(g, days, arm="normal", cancel=None, reverse=None):
    state = 0
    history = []
    for t, (x, y, random_driver) in enumerate(days):
        pick, move, low, high = g[state*2+x]
        if t == cancel or arm == "deny":
            move = 0
        source = random_driver if arm == "sham" else y
        flow = 1-x if move == source+1 else x
        if move and (t == reverse or arm == "invert"):
            flow = 1-flow
        state = (low, high)[flow] if arm != "reset" else 0
        history.append((pick, move, 10*int(pick == y)-2*int(move > 0)))
    return history


def branches(g, days):
    original = reference(g, days)
    probes = changed = signed = 0
    returns = [0]*3
    for t, (_, action, _) in enumerate(original[:-1]):
        if not action:
            continue
        probes += 1
        other = reference(g, days[:t+2], reverse=t)[-1][0]
        pick = original[t+1][0]
        changed += pick != other
        signed += (pick == days[t][1])-(other == days[t][1])
        if t < len(days)-8:
            canceled = reference(g, days[:t+9], cancel=t)
            for i, lag in enumerate((1, 4, 8)):
                returns[i] += sum(original[j][2]-canceled[j][2] for j in range(t, t+lag+1))
    return (probes, changed, signed), (sum(bool(r[1]) for r in original[:-8]), *returns)


class Contracts(unittest.TestCase):
    def test_identification(self):
        for x in (0, 1):
            self.assertEqual([downstream(x, d, 0) for d in (0, 1)], [x, x])
            for action in (1, 2):
                self.assertEqual(downstream(x, action-1, action), 1-x)
                self.assertEqual(downstream(x, 2-action, action), x)

    def test_timing(self):
        # Always flip gate zero at level zero. Next choice tracks last driver.
        g = [[1, 1, 0, 1]]*2 + [[0, 1, 0, 1]]*2
        days = [(0, 0, 0), (0, 0, 1), (0, 1, 0)]
        self.assertEqual(list(replay(g, days)), [(1, 0, -2), (1, 1, 8), (1, 0, -2)])
        self.assertEqual(periodic(days, 2), 16)
        self.assertEqual(periodic(days, 0), 20)

    def test_forks_and_selection(self):
        rng = Random(23)
        for states in (1, STATES):
            g = founder(rng, states)
            for seed in range(50):
                days = river(seed, 32)
                before = [row[:] for row in g]
                child = mutate(g, rng)
                self.assertEqual(before, g)
                g = child
                expected, gains = branches(g, days)
                self.assertEqual(counterfactual(g, days), expected)
                self.assertEqual(isolated(g, days), gains)
                for sham in (False, True):
                    history = reference(g, days, "sham" if sham else "normal")
                    self.assertEqual(fitness(g, days, sham), sum(r[2] for r in history))


def audit(record):
    seed, mode, pop = record["seed"], record["mode"], record["pop"]
    states = 1 if mode == "reactive" else STATES
    assert len(pop) == SIZE
    counts = Counter(tuple(map(tuple, g)) for g in pop)
    for g in counts:
        assert len(g) == 2*states
        for a, b, c, d in g:
            assert a in range(2) and b in range(3) and c in range(states) and d in range(states)
    for arm in ARMS:
        days = river(f"test/{seed}", LENGTH, HAZARDS.get(arm, 8))
        payments = meals = energy = 0
        for g, n in counts.items():
            history = reference(g, days, arm)
            payments += n*sum(move > 0 for _, move, _ in history)
            meals += n*sum(r[0] == day[1] for r, day in zip(history, days))
            energy += n*sum(r[2] for r in history)
        assert [payments, meals, energy] == record["scores"][arm], (seed, mode, arm)
    if mode == "reactive":
        for arm in ("reset", "sham", "invert"):
            assert record["scores"][arm] == record["scores"]["normal"]


if __name__ == "__main__":
    if len(sys.argv) == 1:
        unittest.main()
    else:
        records = load(sys.argv[1])
        for record in records.values():
            audit(record)
        print("Replayed", len(records)*SIZE*len(ARMS), "controller trajectories")
