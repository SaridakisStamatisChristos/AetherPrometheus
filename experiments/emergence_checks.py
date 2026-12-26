import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from emergence import OPS, act, founders, advance
from emergence_campaign import assay
from runtime import Habitat, Runtime, inspect


class Tests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_energy_accounting(self):
        for rich in (0, 1):
            for a in founders(7)["agents"]:
                result = act(a, rich, 1, 3, 0)
                reward = 12 * (result["large"] == rich)
                cost = sum(3 - (x == rich) for x, _ in result["small"])
                self.assertEqual(result["delta"], reward - cost - 3)

    def test_no_rescue(self):
        state = founders(3)
        for a in state["agents"]:
            a["genome"] = [OPS.index("stop")] * 12
        for day in range(1, 11):
            advance(state, 3, day, "volatile")
        self.assertEqual(state["agents"], [])

    def test_decoy(self):
        state = founders(42)
        self.assertEqual(assay(state, 42, "decoy")["net"],
                         assay(state, 42, "decoy", intervention="feedback")["net"])

    def test_resume_and_rollback(self):
        for name, lengths in (("long", [40]), ("split", [19, 21])):
            for length in lengths:
                with closing(Habitat(self.root/name)) as h:
                    for _ in range(length):
                        h.advance()
                    if h.age == 19:
                        with patch("runtime.encode", side_effect=RuntimeError):
                            with self.assertRaises(RuntimeError):
                                h.advance()
                        self.assertEqual(h.age, 19)
        with closing(Habitat(self.root/"long")) as a, closing(Habitat(self.root/"split")) as b:
            self.assertEqual(list(a.db.iterdump()), list(b.db.iterdump()))
        self.assertEqual(inspect(self.root/"split", 0)["age"], 40)

    def test_separate_databases(self):
        path = self.root/"world"
        with closing(Habitat(path)) as h:
            h.advance()
        with self.assertRaises(ValueError):
            Runtime(path, portable=True)
        with self.assertRaises(ValueError):
            Habitat(path, regime="fixed")


if __name__ == "__main__":
    unittest.main()
