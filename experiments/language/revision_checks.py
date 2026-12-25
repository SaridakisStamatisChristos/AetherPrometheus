import unittest

from revision import induce, matches, study


class RevisionTests(unittest.TestCase):
    def test_stable(self):
        self.assertEqual(induce({x: 0 for x in range(256)}), [])

    def test_isolated_exception(self):
        examples = {19 ^ (1 << bit): 0 for bit in range(8)}
        examples[19] = 1
        self.assertEqual(induce(examples), [[255, 19]])

    def test_relation(self):
        target = {x: (x & 3) in (0, 3) for x in range(256)}
        guards = induce(target)
        self.assertEqual(len(guards), 2)
        for x, y in target.items():
            self.assertEqual(any(matches(g, x) for g in guards), y)

    def test_reject_complexity(self):
        self.assertIsNone(induce({x: x.bit_count() % 2 for x in range(256)}))

    def test_unseen_prediction(self):
        tree = {"args": [0], "table": "01"}
        trace = []
        def read(x):
            self.assertNotIn(x, trace)
            self.assertNotEqual(x, 0)
            trace.append(x)
            return (x & 1) ^ int(x & 42 == 0)
        result = study(tree, [[0, 1]], "active", 8, read)
        self.assertEqual(len(trace), 8)
        self.assertEqual(result["guards"], [[42, 0]])
        self.assertNotIn(5, trace)
        self.assertTrue(matches(result["guards"][0], 5))


if __name__ == "__main__":
    unittest.main()
