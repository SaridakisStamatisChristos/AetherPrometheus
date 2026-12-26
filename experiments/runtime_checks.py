"""Cross-engine tests, including a process restart and injected rollback."""
from contextlib import closing
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest

from runtime import Runtime

FULL = "--full" in sys.argv
if FULL:
    sys.argv.remove("--full")


class Checks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def start(self, name="main", **opts):
        return closing(Runtime(self.root / name, portable=not FULL, **opts))

    def capture(self, name):
        with closing(sqlite3.connect(self.root / name)) as db:
            return list(db.iterdump())

    def test_restart(self):
        for name, sessions in (("main", [13]), ("split", [7, 6])):
            for steps in sessions:
                with self.start(name) as r:
                    for _ in range(steps):
                        tick = r.advance()
                        self.assertEqual(sum(tick["costs"].values()), r.budget)
                        xs = [x for x, _ in tick["binary"]["readings"]]
                        self.assertEqual(len(set(xs)), tick["costs"]["binary"])
                        self.assertEqual(r.age, r.frontier.age)
                        self.assertEqual(r.age, r.lab.pop.age)
                    if FULL:
                        self.assertEqual(r.db.execute("SELECT COUNT(*) FROM events").fetchone()[0], 5*r.age)
                        self.assertTrue(r.db.execute("SELECT 1 FROM edges WHERE target LIKE 'study:%'").fetchone())
        self.assertEqual(self.capture("main"), self.capture("split"))

    def test_atomic_failure(self):
        with self.start() as r:
            r.advance()
            before = self.capture("main")
            def fault(*args):
                raise ArithmeticError("simulated failure")
            r.measure = fault
            with self.assertRaises(ArithmeticError):
                r.advance()
            with self.assertRaises(RuntimeError):
                r.advance()
        self.assertEqual(before, self.capture("main"))
        with self.start() as r:
            self.assertEqual(r.advance()["age"], 2)

    def test_settings_and_writer(self):
        with self.start() as first, self.start() as second:
            first.advance()
            with self.assertRaisesRegex(RuntimeError, "writer"):
                second.advance()
        with self.assertRaises(ValueError):
            with self.start(budget=100):
                pass

    def test_exchange(self):
        with self.start("on") as a, self.start("off", exchange=False) as b:
            x, y = a.advance(), b.advance()
            self.assertTrue(x["imports"])
            self.assertFalse(y["imports"])
            self.assertNotEqual(a.state["binary"]["vocab"], b.state["binary"]["vocab"])


if __name__ == "__main__":
    unittest.main()
