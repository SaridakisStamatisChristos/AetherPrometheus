import unittest
from statistics import mean

from crossplay import census, score, traits
from lifetime import forage, founders


class Checks(unittest.TestCase):
    def test_exact_against_direct_encounters(self):
        for seed in range(10):
            state = founders(seed)
            agents = state["agents"]
            rates = []
            for receiver in agents:
                hits = []
                for sender in agents:
                    if sender is receiver or sender["patch"] != receiver["patch"]:
                        continue
                    for rich in (0, 1):
                        signal = forage(dict(sender), rich, 0)[2]
                        hits.append(forage(dict(receiver), rich, max(0, signal))[1])
                rates.append(mean(hits))
            sample = census(state)
            self.assertAlmostEqual(score(sample, sample, local=True), mean(rates))

    def test_matched_and_inverted(self):
        first = [(i, 0, 1, 1) for i in range(4)]
        second = [(i, 0, -1, -1) for i in range(4)]
        self.assertEqual(score(first, first, True), 1)
        self.assertEqual(score(second, first), 0)
        self.assertEqual(score(first, [(0, 0, 0, 0)]), .5)

    def test_no_self_credit(self):
        pop = [(0, 0, 1, 1), (1, 0, -1, -1)]
        self.assertEqual(score(pop, pop, True), 0)
        self.assertEqual(score(pop, pop, exclude_self=True), 0)

    def test_absence_is_blank(self):
        self.assertEqual(traits({"memory": 1, "turns": 0, "genome": [0]*12}), (0, 0))


if __name__ == "__main__":
    unittest.main()
