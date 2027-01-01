"""Enumerate the complete small-controller class. No test score enters evolution."""
import csv
from itertools import combinations_with_replacement
from statistics import mean
from islands_report import compare
from invention_extract import score

names="compose wires vertical disconnected scramble one-gate two-gates".split()
bases=(251000,252000,253000)


def records(path):
    with open(path) as f:
        yield from csv.reader(f)


def ceilings():
    inputs=[sum(((m>>i)&1)<<m for m in range(16)) for i in range(4)]+[0,65535]
    keys=set()
    def visit(lines,n):
        if n:
            for a,b in combinations_with_replacement(lines,2):
                visit(lines+[65535^(a&b)],n-1)
        else:
            spread=[sum(((x>>m)&1)<<(2*m) for m in range(16)) for x in lines]
            keys.update(a+2*b for a in spread for b in spread)
    for gates in range(3):
        visit(inputs,gates)
        best=max(map(score,keys))
        print("up to",gates,"gates",len(keys),"distinct functions, ceiling",best)
        assert best==12+gates
        yield keys.copy()


def campaign():
    classes=list(ceilings())
    data={}
    for line in records("invention.csv"):
        seed,k,t,n,births,deaths,acts,tries,taken,imports,changes=map(int,line[:11])
        group=[tuple(map(int,item.split(":"))) for item in line[11:]]
        assert (seed,k,t) not in data and n==64+births-deaths==sum(x[1] for x in group)
        assert 0<=taken<=3*tries<=3*acts and changes<=births
        if k==3:
            assert tries==taken==0
        if k in (1,2):
            assert not imports
        if t==0 or k in (1,5,6):
            limit=0 if not t or k==1 else k-4
            assert all(key in classes[limit] for key,_,_ in group)
        data[seed,k,t]=[n,len(group),sum(count*score(key) for key,count,_ in group),
            sum(c for key,c,_ in group if score(key)>12),
            sum(c for key,c,_ in group if score(key)>13),
            sum(c for key,c,_ in group if score(key)==15),
            sum(c for key,c,_ in group if key not in classes[2]),
            max((d for key,c,d in group if score(key)==15),default=0),imports,taken,acts,births]
    assert len(data)==48*(7*4+1)
    print("time arm live mean_score above12 above13 perfect outside_2_gate_class worlds_above12 worlds_perfect imports transfers actions births")
    for t in (0,512,2048,4096,16384):
        for k,name in enumerate(names):
            if (t==16384 or not t) and k:
                continue
            g=[data[b+i,k,t] for b in bases[:2] for i in range(24)]
            total=list(map(sum,zip(*g)))
            print(t,name,total[0],round(total[2]/total[0],4),*total[3:7],
                  sum(x[3]>0 for x in g),sum(x[5]>0 for x in g),*total[8:])
    for base in bases[:2]:
        print("Panel",base,"mean screen score per living circuit at 4096")
        for arm in (1,2,3,4,5,6):
            a=[data[base+i,0,4096] for i in range(24)]
            b=[data[base+i,arm,4096] for i in range(24)]
            # Extinctions are omitted from this comparison, never scored as zero.
            diffs=[x[2]/x[0]-y[2]/y[0] for x,y in zip(a,b) if x[0]*y[0]]
            if len(diffs)==24:
                compare("compose minus "+names[arm],diffs)
            else:
                print("incomplete pairs",names[arm],len(diffs))


def transfer():
    data={}
    for row in records("transplants.csv"):
        s,c,m,n,b,acts,tries,taken,earned=map(int,row)
        assert (s,c,m) not in data and 0<=taken<=3*tries<=3*acts
        if m==-3:
            assert taken==tries==0
        data[s,c,m]=(taken/tries if tries else 0,n,b,earned)
    assert len(data)==72*80
    for base in bases:
        print("Transfer panel",base,"averaging both climates within each seed")
        def group(i,m,j):
            return mean(data[base+i,c,m][j] for c in (0,1))
        for j,label in enumerate(("portions/attempt","population","births","gross energy ticks")):
            table=[[group(i,m,j) for m in range(-4,36)] for i in range(24)]
            averages=list(map(mean,zip(*table)))
            direct=max(range(4,40),key=averages.__getitem__)
            print(label,"native off noise perfect best-fixed-direct (ID)",*(round(x,4) for x in averages[:4]),
                  round(averages[direct],4),direct-4)
            compare("perfect minus per-world best direct",[x[3]-max(x[4:]) for x in table])
            compare("perfect minus native",[x[3]-x[0] for x in table])


if __name__=="__main__":
    campaign()
    transfer()
