import copy
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from lifetime import advance, forage, founders, offspring, weather
from lifetime_campaign import assay, relay, reversal
from runtime import Habitat, inspect
from random import Random


class Checks(unittest.TestCase):
    def test_energy_only(self):
        state = founders(40)
        initial = {a["id"]: a["energy"] for a in state["agents"]}
        row = advance(state, 40, 1, "shared-fast", 24)
        actions = {r["id"]: r for r in row["actions"]}
        self.assertEqual(len(actions), 24)
        for a in state["agents"]:
            hit = actions.get(a["id"], {}).get("hit", 0)
            self.assertEqual(a["energy"], initial[a["id"]] - 3 + 9*hit)

    def test_no_inherited_experience(self):
        parent = founders(7)["agents"][0]
        parent.update(energy=57, memory=1, turns=40)
        child = offspring(parent, 48, Random(0))
        self.assertEqual(child["energy"] + parent["energy"], 57)
        self.assertEqual((child["turns"], child["memory"]), (0, 0))

    def test_feedback_after_choice(self):
        for a in founders(7)["agents"]:
            self.assertEqual(forage(dict(a), 1, 0, receipt=1)[:2],
                             forage(dict(a), 1, 0, receipt=0)[:2])

    def test_frozen_interventions(self):
        state = founders(99)
        before = copy.deepcopy(state)
        assay(state, 99, "private", "erase")
        self.assertEqual(state, before)
        self.assertEqual(weather(99, 1, "private", state["agents"]),
                         weather(99, 8, "private", state["agents"]))

    def test_diagnostics(self):
        a = founders(1)["agents"][0]
        a["genome"] = [0, 0, 1, 1] + [1, 0, 1, 0, 0, 1, 0, 1]
        self.assertTrue(reversal(a))
        sender = dict(a, genome=[0]*4 + [4, 2]*4)
        receiver = dict(a, genome=[0, 1, 0, 1] + [0]*8)
        self.assertTrue(relay(sender, receiver))
        self.assertFalse(relay(receiver, sender))

    def test_restart(self):
        with TemporaryDirectory() as home:
            path = Path(home)/"life"
            state = founders(11)
            for start in (1, 21):
                with closing(Habitat(path, seed=11, regime="private")) as db:
                    for day in range(start, start+20):
                        self.assertEqual(db.advance(), advance(state, 11, day, "private"))
            self.assertEqual(inspect(path, 40)["age"], 40)
            with self.assertRaises(ValueError):
                Habitat(path, seed=11, regime="volatile")


if __name__ == "__main__":
    unittest.main()
