from blind import Observer
from universe import Universe, rollout
import unittest


class Checks(unittest.TestCase):
    def setUp(self):
        self.learner=Observer()
        self.addCleanup(self.learner.close)

    def test_transcript_replay(self):
        for strategy in ("active","random","coverage"):
            before,log=self.learner.study(Universe(17,2).step,strategy)
            replay=iter(log)
            def sensor(q):
                request,response=next(replay)
                self.assertEqual(q,request)
                return response
            after,repeated=self.learner.study(sensor,strategy)
            self.assertEqual((before,log),(after,repeated))

    def test_restart(self):
        import sqlite3
        import tempfile
        from contextlib import closing
        from lab import initialize, advance
        from observatory import snapshot
        settings = (42, "coverage", 8)
        with tempfile.TemporaryDirectory() as home:
            for age in (1, 2):
                with closing(sqlite3.connect(home + "/test.sqlite")) as db:
                    initialize(db, *settings)
                    self.assertEqual(advance(db, self.learner, *settings)[0], age)
                    self.assertEqual(len(snapshot(db)["claims"]), age)
                    with self.assertRaises(ValueError):
                        initialize(db, 43, "coverage", 8)

    def test_sensor_only(self):
        def unseen(row):
            return [row[(i+5)%len(row)] for i in range(len(row))]
        model,_=self.learner.study(unseen)
        self.assertEqual(model["offsets"],[5])
        self.assertEqual(model["outputs"],[0,1,2])

    def test_no_hidden_metadata(self):
        sent=[]
        exchange=self.learner.exchange
        def log(packet):
            sent.append(packet)
            return exchange(packet)
        self.learner.exchange=log
        _,trace=self.learner.study(Universe(9999,3).step)
        self.assertEqual(sent,[[17,3,16,"active"]]+[v for _,v in trace])

    def test_rare_exception_survives_rollout(self):
        world = Universe(42, 3)
        copy = {"status": "proposed", "offsets": [world.axes[0]], "outputs": [0, 1, 2]}
        self.assertTrue(rollout(world, copy, 4203))
        self.assertFalse(world.audit(copy))

    def test_false_prediction_detected(self):
        w=Universe(20,0)
        m,_=self.learner.study(w.step)
        self.assertTrue(w.audit(m))
        m["outputs"][0]=(m["outputs"][0]+1)%3
        self.assertFalse(w.audit(m))


if __name__=="__main__":
    unittest.main()
