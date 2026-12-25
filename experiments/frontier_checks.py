import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from frontier import Frontier
from observatory import snapshot
from questions import X,Y,MOVES,construct,instrument,shape
from discovery import multiply,add,discover,value


class Checks(unittest.TestCase):
    def test_exact_oracle(self):
        a,b=X,Y
        for _ in range(3):
            a,b=add(multiply(a,b),X),add(a,Y)
        for move in MOVES:
            f=instrument(move,a,b,-2,1)
            p=construct(move,a,b,-2,1)
            for x,y in [(-11,9),(0,0),(5,-4),(18,13)]:
                self.assertEqual(value(p,x,y),f(x,y))

    def test_inheritance(self):
        parent={(7,1):3,(2,5):-1}
        target=add(multiply(parent,Y),X)
        sensor=lambda x,y:value(target,x,y)
        self.assertIsNone(discover(sensor,[],42)[0])
        self.assertEqual(discover(sensor,[parent],42)[0],target)

    def test_no_coefficient_inflation(self):
        self.assertEqual(shape({(2,1):2}),shape({(1,2):7,(0,0):3}))
        self.assertNotEqual(shape(X),shape(multiply(X,Y)))

    def test_live(self):
        import json, shutil, subprocess
        from urllib.request import urlopen
        from observatory import serve
        with TemporaryDirectory() as d:
            path=Path(d)/"live.sqlite"
            a=Frontier(path,42,"economical")
            for _ in range(24):
                a.advance()
            server=serve(path,0)
            try:
                root=f"http://127.0.0.1:{server.server_port}"
                with urlopen(root+"/data",timeout=5) as response:
                    self.assertEqual(len(json.load(response)["ages"]),24)
                if shutil.which("google-chrome"):
                    page=subprocess.check_output(["google-chrome","--headless","--disable-gpu",
                        "--virtual-time-budget=5000","--dump-dom",root],text=True,timeout=30)
                    self.assertIn('data-id="24"',page)
                    self.assertIn('>Discovery and novelty</h2>',page)
            finally:
                server.shutdown()
                server.server_close()
                a.db.close()

    def test_restart(self):
        with TemporaryDirectory() as d:
            p=Path(d)/"state.sqlite"
            a=Frontier(p)
            b=Frontier(":memory:")
            for _ in range(42):
                a.advance()
            a.db.close()
            a=Frontier(p)
            for _ in range(42):
                a.advance()
            for _ in range(84):
                b.advance()
            for table in ("studies","events","edges"):
                self.assertEqual(list(a.db.execute("SELECT * FROM "+table)),list(b.db.execute("SELECT * FROM "+table)))
            state=snapshot(a.db)
            self.assertEqual(len(state["ages"]),84)
            self.assertIn("measurement",state["claims"][0])
            a.db.close()
            b.db.close()

if __name__=="__main__":
    unittest.main()
