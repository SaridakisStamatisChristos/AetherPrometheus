"""Reconstruct the first open world's census using only birth and death records."""
import csv
import sys
from lifetimes_report import load


def audit(file, data):
    living={}
    created=edits=deaths=deepest=last=0
    peak=0
    events=iter(csv.reader(file))
    event=next(events,None)
    for day in (32,256,1024,4096):
        while event and int(event[0])<=day*100:
            t,kind,key,*values=event
            t,key=int(t),int(key)
            assert t>=last
            last=t
            if kind=="B":
                parent,root,depth,p,origin,*genes=map(int,values)
                assert key==created+1 and len(genes)==47 and 0<=p<144
                assert all(0<=x<limit for x,limit in zip(genes,[5,9,16]+[16,65536,65536,16,16,256,16,4,4,2,9]*4))
                if parent:
                    born,family,level,old=living[parent]
                    assert t>=born+80 and root==family and depth==level+1
                    x,y=origin%12,origin//12
                    assert p in (12*y+(x+1)%12,12*y+(x-1)%12,(origin+12)%144,(origin-12)%144)
                    diff=sum(a!=b for a,b in zip(genes,old))
                    assert diff<=1
                    edits+=diff
                else:
                    assert t==depth==0 and key==root<=64 and origin==-1
                created+=1
                living[key]=(t,root,depth,genes)
                peak=max(peak,len(living))
                deepest=max(deepest,depth)
            else:
                assert kind=="D" and living.pop(key)[0]+80<=t
                deaths+=1
            event=next(events,None)
        r=data[221000,0,day]
        assert r[3:11]==[len(living),peak,created-64,deaths,edits,len({x[1] for x in living.values()}),
                         max(x[2] for x in living.values()),deepest]
        assert r[20:25]==[sum(x[3][0]==i for x in living.values()) for i in range(5)]
        ages=[day*100-x[0] for x in living.values()]
        assert r[11:13]==[max(ages),min(ages)]
    assert event is None
    print("Verified",created,"individuals and",deaths,"deaths")


if __name__=="__main__":
    with open(sys.argv[1]) as file:
        audit(file,load(sys.argv[2]))
