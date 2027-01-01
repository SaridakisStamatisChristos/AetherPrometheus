"""No behavioral measurement feeds back into the life engine."""
import csv
import sys
from statistics import mean
from islands_report import compare

fields="""seed arm shock time live births deaths built stored held builds joint loads puts
takes shared remote blocked claims swaps eaten lost legacy qualified specialists
builders gatherers depositors traders groups formed dissolved biggest settled streak roads
uses post rediscovered oldUses revivals returns transferred attempts""".split()
names="open baseline stationary-cargo private no-objects no-return".split()
conditions="normal dry dry-locked dry-no-tools prolonged no-tools locked".split()
bases=(271000,272000)
seeds=[base+i for base in bases for i in range(24)]


def read(path):
    data={}
    with open(path) as f:
        for row in csv.reader(f):
            v=list(map(int,row))
            assert len(v)==len(fields) and min(v)>=0
            r=dict(zip(fields,v))
            key=tuple(v[:4])
            assert key not in data
            assert r["live"]==64+r["births"]-r["deaths"]
            assert r["loads"]==r["held"]+r["stored"]+r["lost"]+r["eaten"]
            assert r["legacy"]<=r["shared"]<=r["takes"]<=r["puts"]
            assert r["specialists"]==sum(v[25:29])<=r["qualified"]<=r["deaths"]
            assert r["settled"]<=r["built"]<=144 and r["stored"]<=16*r["built"]
            if v[1]==1:
                assert not any(v[7:36])
            if v[1]==2:
                assert not r["remote"]
            if v[1]==3:
                assert not (r["shared"] or r["swaps"])
            if v[1]==4:
                assert not r["uses"]
            if v[1]==5:
                assert not r["returns"]
            data[key]=r
    return data


def report(main,forks):
    assert len(main)==912 and len(forks)==3024
    for s in seeds:
        for k in range(7):
            assert dict(forks[s,0,k,2048],shock=0)==main[s,0,0,2048]
            if k in (3,5):
                assert forks[s,0,k,3072]["uses"]==main[s,0,0,2048]["uses"]
            if k in (2,6):
                assert forks[s,0,k,3072]["takes"]==main[s,0,0,2048]["takes"]
    cols="live built stored shared remote swaps formed settled streak specialists".split()
    print("Census means and cumulative events per world")
    print("time arm alive",*cols)
    for t in (512,2048,4096,16384):
        for k,name in enumerate(names):
            if t==16384 and k: continue
            g=[main[s,k,0,t] for s in seeds]
            print(t,name,sum(r["live"]>0 for r in g),*(round(mean(r[m] for r in g),3) for m in cols))
    g=[main[s,0,0,16384] for s in seeds]
    print("Extended totals and worlds with positive values")
    for j in fields[4:]:
        print(j,sum(r[j] for r in g),sum(r[j]>0 for r in g))
    print("World with longest run",max((r["streak"],r["seed"]) for r in g))
    print("Ever qualifying",sum(r["streak"]>=3 for r in g))
    print("Branch alive-at-end collapsed recovered mean living at 2048 2060 2080 2096 2112 2176 2304 2560 3072")
    for k,title in enumerate(conditions):
        series=[[forks[s,0,k,t]["live"] for t in (2048,2060,2080,2096,2112,2176,2304,2560,3072)] for s in seeds]
        low=[a for a in series if min(a[1:5])*2<=a[0]]
        print(title,sum(a[-1]>0 for a in series),len(low),sum(a[-1]*5>=4*a[0] for a in low),
              *(round(mean(c),2) for c in zip(*series)))
        print("  earlier floor objects reused after gap",sum(forks[s,0,k,3072]["revivals"] for s in seeds),
              "worlds",sum(forks[s,0,k,3072]["revivals"]>0 for s in seeds))
    print("Economic flow. Worlds with positive pre-shock shared draws or swaps, at least half lost, recovered to 80 percent")
    for k in (0,1,4):
        def flow(s,t):
            row=forks[s,0,k,t]
            return row["shared"]+row["swaps"]
        active=lost=back=0
        for s in seeds:
            prior=main[s,0,0,512]
            initial=flow(s,2048)-prior["shared"]-prior["swaps"]
            if initial:
                active+=1
                if 2*(flow(s,2112)-flow(s,2048))*24<=initial:
                    lost+=1
                    back+=5*(flow(s,3072)-flow(s,2560))*3>=4*initial
        print(conditions[k],active,lost,back)
    for base in bases:
        print("Panel",base,"paired mean population difference across 2176, 2304, 2560, 3072")
        for a,b in [(0,1),(0,5),(0,6),(1,2),(1,3),(1,4)]:
            compare(conditions[a]+" minus "+conditions[b],
                    [mean(forks[s,0,a,t]["live"]-forks[s,0,b,t]["live"] for t in (2176,2304,2560,3072))
                     for s in range(base,base+24)])


if __name__=="__main__":
    report(read(sys.argv[1]),read(sys.argv[2]))
