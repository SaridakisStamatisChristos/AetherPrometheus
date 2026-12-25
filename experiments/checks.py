import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from civilization import Population, cost, effect, PRIMITIVES
from universes import simulate, suite


class Checks(unittest.TestCase):
    def test_checkpoint(self):
        for mode in ("random","novelty","evolve","market"):
            with TemporaryDirectory() as d:
                path = Path(d)/"culture.json"
                p = Population(87,mode)
                for _ in range(12):
                    p.advance()
                p.save(path)
                resumed = Population.load(path)
                for _ in range(8):
                    p.advance()
                    resumed.advance()
                self.assertEqual(p.schools,resumed.schools)
                data = json.loads(path.read_text())
                data["schools"][0]["weights"] = []
                path.write_text(json.dumps(data))
                with self.assertRaises(ValueError):
                    Population.load(path)

    def test_abstraction(self):
        self.assertEqual(cost("urhd",["urh","ur","hd"]),2)
        self.assertEqual(cost("urhd",[]),4)
        self.assertEqual(cost("urhd",["urhd"]),1)

    def test_induction_and_transfer(self):
        self.assertEqual(set(PRIMITIVES),{"A","B"})
        for n in (13,21,31):
            for op in ("A","B","ArB","dBuAx"):
                self.assertEqual(effect(op,n),simulate(op,n))

    def test_hidden_change(self):
        for n in (13,21):
            cases = list(suite(n))
            self.assertEqual(len(cases),72)
            for i,v in enumerate(cases[48:]):
                self.assertEqual(sum(a!=b for a,b in zip(v,cases[i])),1)


if __name__=="__main__":
    unittest.main()
