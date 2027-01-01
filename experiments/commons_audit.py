"""Reconcile goods, reconstruct residency and test turnover at the longest-lived site."""
import csv
import json
from collections import Counter,defaultdict
from commons_report import read

def audit(path):
    r=read("commons.csv")[271017,0,0,16384]
    stores=[[] for _ in range(144)]
    levels=[0]*144
    bags={}
    born={i:0 for i in range(1,65)}
    dead={}
    counts=Counter()
    visitors=defaultdict(Counter)
    consumers=Counter()
    routes=Counter()
    with open(path) as f:
        for line in csv.reader(f):
            time,op,who,p,x,y=line
            t,a,p,x,y=map(int,(time,who,p,x,y))
            k=(t-1)//3200
            counts[op]+=1
            assert a not in dead
            if op=="B":
                born[a]=t
            elif op=="V":
                visitors[k,p][a]+=1
            elif op=="D":
                dead[a]=t
                assert bags.pop(a,(-1,))[0]==x
                counts["loss"]+=x>=0
            elif op=="H":
                levels[p]+=1
                assert levels[p]==y<=8
            elif op=="E":
                levels[p]-=1
                assert levels[p]==y and x==max(0,len(stores[p])-2*y)
                counts["loss"]+=x
                del stores[p][2*y:]
            elif op=="G":
                assert a not in bags
                bags[a]=(x,p)
            elif op=="P":
                assert bags.pop(a)==(y,x) and len(stores[p])<2*levels[p]
                stores[p].append((a,y,x))
                if x!=p:
                    routes[k,x,p]+=1
                    counts["remote"]+=1
            elif op=="W":
                owner,food,source=stores[p].pop()
                assert owner==x and food==y and a not in bags
                bags[a]=(food,source)
                if x!=a:
                    consumers[k,p]+=1
                    counts["shared"]+=1
                    counts["legacy"]+=x in dead
            elif op=="F":
                assert bags.pop(a)[0]==x
            elif op=="T":
                assert bags[a][0]!=bags[x][0] and x not in dead
                bags[a],bags[x]=bags[x],bags[a]
            else:
                assert op in ("K","X","B")
    for event,name in zip("BDHGPWFKXT",
                          "births deaths builds loads puts takes eaten claims blocked swaps".split()):
        assert counts[event]==r[name],name
    assert counts["loss"]==r["lost"] and len(bags)==r["held"]
    assert sum(map(len,stores))==r["stored"]
    for field in ("shared","remote","legacy"):
        assert counts[field]==r[field]
    makers={}
    uses=later=0
    with open("technology37.csv") as f:
        for t,op,actor,*rest in csv.reader(f):
            if op=="B":
                makers[int(rest[2])]=int(actor)
            if op=="U":
                uses+=1
                maker=makers[int(rest[2])]
                later+=dead.get(maker,10**9)<born[int(actor)]
    assert uses==r["uses"]
    print("tool uses by organisms born after the maker died",later,"of",uses)
    streak=[0]*144
    best=(0,0,0)
    with open("long37.csv") as f:
        for i,row in enumerate(csv.reader(f)):
            if not i:
                continue
            for p,cell in enumerate(row[6:]):
                level,stock,people,duration,item,lock=map(int,cell.split(":"))
                regular=sum(v>=2 for v in visitors[i-1,p].values())
                streak[p]=streak[p]+1 if level and consumers[i-1,p] and regular>=2 else 0
                assert streak[p]==duration
                best=max(best,(duration,i,p))
    length,end,p=best
    assert length==r["streak"]
    start=end-length
    first=visitors[start,p]
    final=visitors[end-1,p]
    print("patch",p,"time",start*32,end*32,"windows",length,"initial visitors",len(first),
          "initial visitors dead before final window",sum(dead.get(i,10**9)<=(end-1)*3200 for i in first),
          "overlap",len(first.keys()&final.keys()),"shared withdrawals",sum(consumers[k,p] for k in range(start,end)))
    print("verified visits",counts["V"],"deposits",counts["P"],"withdrawals",counts["W"])
    with open("routes37.json","w") as out:
        json.dump([[k+1,x,y,n] for (k,x,y),n in routes.items()],out)


if __name__=="__main__":
    audit("chronicle.csv")
