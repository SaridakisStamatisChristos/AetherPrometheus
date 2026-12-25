"""End-to-end reproduction, audit and longitudinal comparisons."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from observatory import Observatory, snapshot
from dashboard_check import check


def run(path,seed,policy,rounds):
    o=Observatory(path,seed,policy)
    try:
        for _ in range(rounds):
            o.advance()
        rows=list(o.db.execute("SELECT * FROM events ORDER BY id"))
        summary=Counter()
        for _,age,domain,topic,e,request,reply,status,truth,witness,name in rows:
            summary[status]+=1
            if age<=32:
                summary["initial_"+status]+=1
            if status in ("verified","retracted","rejected"):
                prediction=list(map(int,reply.split("\t")[1].split()))
                assert (prediction==json.loads(truth))==(status=="verified")
                if witness is not None:
                    assert prediction[witness]!=json.loads(truth)[witness]
            if status=="verified":
                summary[domain]+=1
        summary["initial_unique"]=o.db.execute("SELECT count(*) FROM (SELECT DISTINCT domain,truth FROM events WHERE status='verified' AND age<=32)").fetchone()[0]
        summary["unique"]=o.db.execute("SELECT count(*) FROM (SELECT DISTINCT domain,truth FROM events WHERE status='verified')").fetchone()[0]
        summary["transfers"]=o.db.execute("SELECT count(*) FROM edges WHERE relation='offered'").fetchone()[0]
        summary["institutes"]=o.db.execute("SELECT count(*) FROM institutes").fetchone()[0]
        assert len(snapshot(o.db)["ages"])==o.pop.age
        return rows,summary
    finally:
        o.close()


with TemporaryDirectory() as folder:
    for policy in ["rotation","isolated","adaptive"]:
        total=Counter()
        for seed in [7,42,97,251]:
            db=Path(folder)/f"{policy}-{seed}.sqlite"
            run(db,seed,policy,32)
            rows,summary=run(db,seed,policy,96)
            assert len(rows)==640
            if seed==7:
                check(db)
                assert rows==run(Path(folder)/f"{policy}-continuous.sqlite",seed,policy,128)[0]
            assert {r[4] for r in rows}==set(range(1,10))
            total.update(summary)
        print("V10",policy,dict(total),flush=True)
    print("V10 HTTP and deterministic restart checks passed")
