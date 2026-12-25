import unittest
from campaign import predict, instrument, borrowed
from lexicon import partition, study, variants


class LanguageTests(unittest.TestCase):
    def test_partition(self):
        self.assertEqual(partition({0: [85, 170]}), "01010101")
        self.assertIsNone(partition({0: [1, 2]}))
        self.assertIsNone(partition({0: [85, 170], 1: [1, 4]}))

    def test_rebinding(self):
        self.assertEqual(len(variants(["01010101"])), 3)
        self.assertEqual(variants(["01101001"]), ["01101001"])

    def test_nested_definition(self):
        truth = instrument(0, "nested")
        samples = list(enumerate(truth))
        fixed = study(samples, "fixed", [])
        self.assertIsNone(fixed["tree"])
        a, b = fixed["conflict"]
        self.assertEqual(a[0] % 16, b[0] % 16)
        self.assertNotEqual(a[1], b[1])
        tree = study(samples, "invent", [])["tree"]
        self.assertFalse(borrowed(tree))
        self.assertTrue(any(isinstance(v, dict) and any(isinstance(w, dict)
                            for w in v["args"]) for v in tree["args"]))
        self.assertEqual([predict(tree, i) for i in range(256)], truth)

    def test_no_evidence(self):
        self.assertIsNone(study([], "invent", [])["tree"])

    def test_essential_variables(self):
        for family in ("source", "nested", "transfer"):
            truth = instrument(100, family)
            for i in range(8):
                self.assertTrue(any(y != truth[x ^ (1 << i)] for x, y in enumerate(truth)))


if __name__ == "__main__":
    unittest.main()
