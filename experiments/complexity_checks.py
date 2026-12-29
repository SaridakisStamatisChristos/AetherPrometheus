"""Controller validity, independent cost checks and SQLite restart."""
from contextlib import closing
from copy import deepcopy
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
import unittest

from continuous import advance
from morphology import LIMITS, SENSES, decide, founders, inherit, initial
from runtime import Habitat, inspect


class Checks(unittest.TestCase):
    def test_mutations(self):
        rng = Random(31)
        lengths = set()
        sizes = set()
        for i in range(50):
            brain = initial(43, i)
            for _ in range(100):
                original = deepcopy(brain)
                child = inherit(brain, rng)
                self.assertEqual(original, brain)
                cells, modules = child
                sizes.add(cells)
                lengths.add(sum(map(len, modules)))
                self.assertTrue(modules and all(modules))
                for m in modules:
                    for s, test, n, dst, v in m:
                        self.assertTrue(0 <= s < SENSES+cells and 0 <= test < 3 and n >= 0)
                        self.assertTrue(0 <= dst < len(LIMITS)+cells)
                        bound = LIMITS[dst] if dst < len(LIMITS) else 4
                        self.assertTrue(v >= 0 and (bound is None or v < bound))
                brain = child
        self.assertTrue(min(lengths) < 12 < max(lengths))
        self.assertTrue(min(sizes) == 0 and max(sizes) > 1)

    def test_memory_and_signal(self):
        a = founders(0)["agents"][0]
        a["brain"] = [1, [[[0, 0, 1, 11, 3]], [[12, 0, 3, 10, 97]]]]
        for _ in range(128):
            outputs, _ = decide(a, 0, [0, 0], [0, 0, 3], 2, 0, 0, "adaptive")
            self.assertEqual(outputs[10], 97)
        self.assertEqual(a["energy"], 32-7)
        self.assertEqual(a["fraction"], 0)

    def test_controls(self):
        for arm in ("fixed", "free", "expensive"):
            world = founders(123)
            for d in range(1, 151):
                tick = advance(world, 123, d, arm, audit=True)
                if arm == "free":
                    self.assertEqual(tick["costs"]["cognition"], 0)
                for a in world["agents"]:
                    if arm == "fixed":
                        self.assertEqual(list(map(len, a["brain"][1])), [4]*3)
                        self.assertEqual(a["brain"][0], 1)
                    if a["age"] == 0:
                        self.assertFalse(any(a["cells"]))

    def test_restart(self):
        with TemporaryDirectory() as tmp:
            path = str(Path(tmp)/"dynamic.sqlite")
            world = founders(5)
            for start in (1, 41):
                with closing(Habitat(path, 5, 24, "adaptive")) as db:
                    for day in range(start, start+40):
                        self.assertEqual(db.advance(), advance(world, 5, day, "adaptive", audit=True))
                self.assertEqual(inspect(path, 0)["world"], world)


if __name__ == "__main__":
    unittest.main()
