"""Integration, conservation, extinction and restart checks."""
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from continuous import advance, founders, ARMS
from runtime import Habitat, inspect


class Checks(unittest.TestCase):
    def test_restart(self):
        with TemporaryDirectory() as d:
            path = str(Path(d)/"world.sqlite")
            state = founders(77)
            for start in (1, 41):
                with closing(Habitat(path, 77, 24, "society")) as db:
                    for day in range(start, start+40):
                        self.assertEqual(db.advance(), advance(state, 77, day, audit=True))
                self.assertEqual(inspect(path, 0)["world"], state)
            with self.assertRaises(ValueError):
                Habitat(path, 77, 24, "silent")

    def test_controls(self):
        for regime in ARMS:
            world = founders(19)
            for day in range(1, 201):
                tick = advance(world, 19, day, regime, audit=True)
                if regime == "sealed":
                    self.assertEqual(tick["moves"], 0)
                if regime == "isolation":
                    self.assertEqual(tick["pairs"]+tick["shipments"], 0)
                if regime == "anonymous":
                    self.assertEqual(tick["sanctions"], 0)
                if regime == "bare":
                    self.assertEqual(tick["placements"]+tick["builds"]+tick["support"], 0)
                if regime in ("silent", "reset"):
                    self.assertTrue(all(m == [2, -1] for m in world["signals"]))
                for a in world["agents"]:
                    if a["age"] == 0:
                        self.assertEqual((a["memory"], a["goods"], a["history"]), (0, [0, 0], {}))
                    if regime == "amnesia":
                        self.assertEqual(a["memory"], 0)

    def test_extinction(self):
        world = founders(43)
        for a in world["agents"]:
            a["age"] = 31
        self.assertEqual(advance(world, 43, 1, audit=True)["population"], 0)
        self.assertEqual(advance(world, 43, 2, audit=True)["births"], 0)

    def test_social_input_changes_harvest(self):
        for mark in range(2):
            world = founders(1)
            world["agents"] = world["agents"][:1]
            a = world["agents"][0]
            a["g"] = [0]*len(a["g"])
            a["g"][41] = 1
            world["signals"][0] = [mark, 999]
            tick = advance(world, 1, 1, audit=True)
            self.assertEqual(tick["inherited_reads"], 1)
            self.assertGreater(a["goods"][mark], 0)


if __name__ == "__main__":
    unittest.main()
