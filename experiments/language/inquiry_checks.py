import unittest
from inquiry import revise, select, investigate
from epistemology import certify, confidence, instrument


class Checks(unittest.TestCase):
    def test_decisive_probe(self):
        members = [(bytes([0, 1]), [], {0: 0, 1: y}) for y in [0, 1]]
        self.assertEqual(select(members, [0, 1]), 1)
        self.assertEqual(revise(members, 1, 0), members[:1])
        self.assertFalse(revise(members, 0, 1))

    def test_missing_context(self):
        members = [(bytes([0, 1]), [], {0: 0})]
        self.assertEqual(select(members, [0, 1]), 1)
        self.assertEqual(revise(members, 1, 1)[0][2][1], 1)

    def test_trust(self):
        history = {"group": {"exact": 8, "wrong": 2}}
        self.assertEqual(confidence(history, "new"), .5)
        self.assertEqual(confidence(history, "group"), .75)

    def test_exception(self):
        tree = {"args": [0], "table": "01"}
        self.assertEqual(certify(tree, set(range(80)), lambda x: (x % 2) ^ (x == 255)),
                         (176, [255, 0]))
        self.assertEqual(certify(tree, set(range(80)), lambda x: x % 2), (176, None))

    def test_blind_replay(self):
        truth = instrument(7, "transfer")
        samples = list(enumerate(truth[:64]))
        probes = []
        def read(x, count):
            probes.append((x, count, truth[x]))
            return truth[x]
        result = investigate(samples, [], "active", 16, read)
        replay = iter(probes)
        def recorded(x, count):
            i, n, y = next(replay)
            self.assertEqual((x, count), (i, n))
            return y
        self.assertEqual(investigate(samples, [], "active", 16, recorded), result)
        self.assertEqual(len({x for x, _, _ in probes} - set(range(64))), 16)


if __name__ == "__main__":
    unittest.main()
