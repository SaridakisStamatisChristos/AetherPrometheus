"""Reproducible blind comparison. No scoring data are sent to the learner."""
from collections import Counter
import json
from itertools import product
from blind import Observer
from universe import Universe, rollout


def check_terms(m):
    if m["status"]!="proposed":
        return 0
    table = dict(zip(product(range(3),repeat=len(m["offsets"])),m["outputs"],strict=True))
    for left,right in m["identities"]:
        assert left!=right and set(left)==set(right)=={0,1}
        for pair in product(range(3),repeat=2):
            assert table[tuple(pair[i] for i in left)]==table[tuple(pair[i] for i in right)]
    return len(m["identities"])


def campaign():
    learner=Observer()
    try:
        for budget in (8,32):
            for mode in ("random","active","coverage"):
                metrics=Counter()
                for seed in (7,42,97,251,809,2026,8128,65537):
                    for i in range(20):
                        world=Universe(seed,i)
                        m,trace=learner.study(world.step,mode,budget)
                        # Freeze the submitted object before inspecting any private data.
                        frozen=json.dumps(m,sort_keys=True)
                        exact=world.audit(m)
                        trajectory=rollout(world,m,seed*100+i)
                        assert len(trace)==budget and (exact is not True or trajectory)
                        assert json.dumps(m,sort_keys=True)==frozen
                        metrics["attempts"]+=1
                        if exact:
                            metrics["exact"]+=1
                            metrics[world.family]+=1
                            metrics["identities"]+=check_terms(m)
                        elif exact is False:
                            metrics["wrong"]+=1
                            metrics["lucky_rollout"]+=trajectory
                        else:
                            metrics[m["status"]]+=1
                print("V30",budget,mode,dict(metrics),flush=True)
                assert metrics["attempts"]==160 and metrics["exact"]>0
                assert metrics["inhomogeneous"]==0
    finally:
        learner.close()


if __name__=="__main__":
    campaign()
