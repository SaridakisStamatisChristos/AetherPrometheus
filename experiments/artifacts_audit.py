"""Rebuild all objects, parent links, copies and uses in a durable-world trace."""
from collections import Counter
import csv
import json
import sys
from artifacts_report import read
from invention_extract import output,score


def audit(file,r):
    items={}
    floor={}
    hands={}
    dead={}
    counts=Counter()
    last={}
    last_time=0
    for line in csv.reader(file):
        t,kind,actor,*rest=line
        t,actor=int(t),int(actor)
        assert last_time<=t<=r["time"]*100 and actor not in dead
        last_time=t
        values=list(map(int,rest))
        if kind=="D":
            dead[actor]=t
            hands.pop(actor,None)
        elif kind=="C":
            patch,key=values
            assert floor[patch]==key
            hands[actor]=key
            counts["copies"]+=1
            last.pop((actor,key),None)
        elif kind=="L":
            assert hands.pop(actor)==values[0]
            counts["drops"]+=1
        elif kind=="B":
            root,p,key,op,source,other,baseline,sig,chain,x,y,*gates=values
            assert key==len(items)+1 and op in (4,5,6)
            assert source==hands.get(actor,0 if op==4 else floor.get(p,0))
            assert other==(floor[p] if op==6 else 0)
            code=[0]*5+[x,y]+gates
            assert len(gates)%2==0 and len(gates)<=96
            assert sig==sum(output(code,m)<<(2*m) for m in range(16))
            if source:
                assert items[source]["sig"]==baseline
            if op==4:
                assert baseline==sig
            target=max(score(baseline),score(items[other]["sig"]) if other else 0)
            gain=score(sig)>target
            prior=items.get(source)
            assert chain==(prior["chain"]+1 if prior and prior["maker"]!=actor and gain else 0)
            depth=1+max([items[i]["depth"] for i in [source,other] if i]+[0])
            counts["made"]+=1
            counts["edits"]+=op==5
            counts["merges"]+=op==6
            counts["chains"]+=chain>=2
            counts["improved"]+=gain
            counts["depth"]=max(counts["depth"],depth)
            items[key]=dict(maker=actor,root=root,patch=p,born=t,source=source,other=other,
                            op=op,sig=sig,quality=score(sig),chain=chain,depth=depth,
                            uses=0,post=0,adopted=0)
            floor[p]=key
        else:
            assert kind=="U"
            root,p,key,portable,mask,result,native=values
            assert (hands[actor] if portable else floor[p])==key
            item=items[key]
            assert result==(item["sig"]>>(2*mask))&3
            slot=(actor if portable else 0,key)
            counts["rediscovered"]+=slot in last and t-last[slot]>=3200
            last[slot]=t
            age=t-item["born"]
            counts["age"]=max(counts["age"],age)
            counts["old"]+=age>=51200
            counts["foreign"]+=root!=item["root"]
            for name,value in (("post",item["maker"] in dead),("uses",1),
                               ("adopted",item["chain"]>=2 and actor!=item["maker"])):
                counts[name]+=value
                item[name]+=value
            diff=((mask>>result)&1)-((mask>>native)&1)
            counts["better"]+=diff>0
            counts["worse"]+=diff<0
    assert len(dead)==r["deaths"]
    for field in "made copies edits merges drops uses post foreign rediscovered old better worse improved chains adopted depth age".split():
        assert counts[field]==r[field],(field,counts[field],r[field])
    print("Verified",len(items),"tools and",counts["uses"],"uses")
    for item in items.values():
        item["death"]=dead.get(item["maker"])
    return items


if __name__=="__main__":
    with open(sys.argv[1]) as file:
        items=audit(file,read("artifacts.csv")[261000,int(sys.argv[2]),int(sys.argv[3])])
    with open(sys.argv[4],"w") as out:
        json.dump(items,out,separators=(",",":"))
