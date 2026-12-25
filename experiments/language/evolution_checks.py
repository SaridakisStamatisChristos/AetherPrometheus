import unittest

from ecology import predict, world
from evolution import Population, WORDS, fit, invent, pack


class Checks(unittest.TestCase):
    def test_splits(self):
        for stream in ("stable", "return", "fresh"):
            truth, train, valid, test = world(1234, stream, 26)
            self.assertEqual(sorted(train + valid + test), list(range(256)))
            self.assertEqual([len(train), len(valid), len(test)], [20, 32, 204])
        self.assertEqual(world(1, "stable", 48), world(1, "return", 48))

    def test_recover_operator(self):
        self.assertEqual(len(WORDS), 109)
        for seed in range(12):
            truth, *_ = world(seed, "stable", 0)
            samples = list(enumerate(truth))
            term = invent(samples)
            law = fit(term, *pack(samples))[:5]
            self.assertEqual([predict(law, x) for x in range(256)], truth)

    def test_retirement(self):
        pop = Population(1, "evolve")
        valid = [(1, 0), (2, 0)]
        for step in range(3):
            for m in pop.live:
                m.law = (0, m.words[0], (), 0, 0, 6 if m.identity == 0 else 0)
            event = pop.update(valid, valid)
            if step < 2:
                self.assertIsNone(event)
        self.assertEqual(event["retired"], 0)
        self.assertEqual(event["streak"], 3)
        self.assertEqual(len(pop.live), 8)
        self.assertTrue(set(event["inherited"]) <= set(event["words"]))

    def test_equal_evidence_preserves_population(self):
        pop = Population(2, "evolve")
        for _ in range(6):
            for m in pop.live:
                m.law = (0, m.words[0], (), 0, 0, 0)
            self.assertIsNone(pop.update([(0, 1)], [(0, 1)]))
        self.assertEqual(pop.serial, 8)


if __name__ == "__main__":
    unittest.main()
