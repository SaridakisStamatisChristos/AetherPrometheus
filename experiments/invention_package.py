"""Audit vertical inheritance and simplify an observed circuit without changing any output."""
import csv
import json
from pathlib import Path
from invention_extract import extract, output, score


def prune(c):
    edges=list(zip(c[7::2],c[8::2]))
    values=[sum(((m>>i)&1)<<m for m in range(16)) for i in range(4)]+[0,65535]
    alias=list(range(6))
    for a,b in edges:
        result=65535^(values[a]&values[b])
        values.append(result)
        alias.append(values.index(result))
    compact=[]
    remap={k:k for k in range(6)}

    def trace(i):
        i=alias[i]
        if i not in remap:
            u,v=edges[i-6]
            a,b=trace(u),trace(v)
            remap[i]=6+len(compact)
            compact.append([a,b])
        return remap[i]

    x,y=trace(c[5]),trace(c[6])
    rebuilt=c[:5]+[x,y]+sum(compact,[])
    assert all(output(c,m)==output(rebuilt,m) for m in range(16))
    return dict(x=x,y=y,gates=compact)


def package():
    c=extract()
    history={}
    with open("ancestry.csv") as f:
        for record in csv.reader(f):
            t,child,parent,donor,key,origin,depth,n=map(int,record)
            assert child==len(history)+65 and 0<parent<child and 0<=donor<child and n<=48
            if parent>64:
                old=history[parent]
                assert old[0]<t
                assert (origin,depth)==((old[5],old[6]+1) if old[4]==key else (child,0))
            history[child]=(t,child,parent,donor,key,origin,depth,n)
    assert list(history[c[1]][4:7])==[c[4],c[2],c[3]]
    first=next(r for r in history.values() if score(r[4])==15)
    longest=max(r[6] for r in history.values() if score(r[4])==15)
    print("first perfect birth",first,"parent score",score(history[first[2]][4]),"longest streak",longest)
    compact=prune(c)
    print("functionally deduplicated and reachable gates",len(compact["gates"]))
    obj=dict(seed=c[0],slot=c[1],key=c[4],original=(len(c)-7)//2,first=first[1],
             time=first[0]/100,parent=history[first[2]][4],streak=longest,**compact)
    page=Path(__file__).with_name("invention.html").read_text()
    Path("circuit-lab.html").write_text(page.replace("/*DATA*/null",json.dumps(obj)))
    frames=Path("invention.jsonl").read_text().splitlines()
    assert len(frames)==129 and json.loads(frames[-1])["time"]==16384
    view=Path(__file__).with_name("frontier.html").read_text()
    view=view.replace("AETHERPROMETHEUS / 34","AETHERPROMETHEUS / 35").replace("v34 view","v35 view")
    Path("observatory.html").write_text(view.replace('>[]</script>', '>['+','.join(frames)+']</script>'))


if __name__=="__main__":
    package()
