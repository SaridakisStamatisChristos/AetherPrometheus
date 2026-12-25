"""Paired generation and matched-question ablation. No targets enter the solver."""
from collections import Counter
import json
from frontier import Frontier
from discovery import discover,unpack,value
from questions import instrument,shape,START

totals=Counter()
for seed in (7,42,97,251,809,2026,8128,65537):
    for policy in ("random","frontier"):
        lab=Frontier(":memory:",seed,policy)
        for _ in range(512):
            lab.advance()
        s=lab.summary()
        if policy=="frontier":
            assert s["structures"]>0 and s["transfer"]>0
        cold={shape(p) for p in START}
        used=matched=early=late=recovered=0
        for row in lab.db.execute("SELECT * FROM studies ORDER BY id"):
            i,move,a,b,h,k,target,proposal,method,trace,level,novel,distinct,retry=row
            target=unpack(json.loads(target))
            oracle=instrument(move,lab.published[a],lab.published[b],h,k)
            probes=json.loads(trace)
            assert len(probes)<=(level+1)*(level+2)//2+5
            assert all(oracle(x,y)==v for x,y,v in probes)
            if method in ("interpolation","transfer"):
                assert unpack(json.loads(proposal))==target
                assert all(value(target,x,y)==oracle(x,y) for x,y in [(-11,13),(17,-19)])
                recovered+=int(bool(retry))
            used+=len(probes)
            if used<=6000:
                matched+=novel
            if i<=128: early+=novel
            if i>384: late+=novel
            if policy=="frontier":
                inferred,_,_=discover(oracle,[],seed*100000+i,level)
                if inferred==target: cold.add(shape(target))
        s.update(at6000=matched,early=early,late=late,recovered=recovered)
        if policy=="frontier":
            s["cold_structures"]=len(cold)-len({shape(p) for p in START})
        print("V20",seed,policy,s,flush=True)
        for key,v in s.items(): totals[policy+"_"+key]+=v
        lab.db.close()
print("FRONTIER TOTAL",dict(totals))
