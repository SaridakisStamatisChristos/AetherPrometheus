"""Audit population ledgers, then compare whole worlds by seed."""
import csv
from statistics import mean
import sys
from islands_report import compare

names = "open sterile clone dispersed generalist single still famine".split()
bases = (221000,222000)
seeds = [base+i for base in bases for i in range(24)]


def load(path):
    data = {}
    with open(path) as f:
        for record in csv.reader(f):
            r = list(map(int,record))
            seed, arm, t, n, peak, births, deaths, edits, roots, depth, maximum, oldest, youngest, last, acts, moves, contacts, energy, income, costs = r[:20]
            key = seed,arm,t//100
            assert key not in data and t%100==0 and len(r)==35
            assert n == sum(r[20:25]) == 64+births-deaths and peak>=max(64,n)
            assert energy == 64*256+income-costs and (energy>0)==bool(n)
            assert 0<=edits<=births and 0<=roots<=min(64,n) and depth<=maximum<=births
            assert 0<=youngest<=oldest<=t and last<=t
            assert 0<=moves<=acts and 0<=contacts<=acts
            assert r[25]==r[34]==0
            raw = sum(r[25+2*j]*j+r[26+2*j]*(4-j) for j in range(5))
            assert 0<=raw*8-income<=24*acts
            if arm==1:
                assert births==0
            if arm==2:
                assert edits==0
            if arm==4:
                assert n==r[22]
            if arm==6:
                assert moves==0
            data[key]=r
    return data


def both(r):
    return min(r[20],r[24])>0


def report(short,long):
    assert len(short)==1536 and len(long)==3072
    for base in bases:
        print("Panel",base)
        print("time arm surviving worlds_with_both mean_live peak births deaths mutations roots living_depth moves_per_action contacts_per_action")
        for t in (32,256,1024,4096):
            groups=[]
            for arm,name in enumerate(names):
                g=[short[s,arm,t] for s in range(base,base+24)]
                groups.append(g)
                print(t,name,sum(r[3]>0 for r in g),sum(map(both,g)),
                      *("%.3f"%mean(r[i] for r in g) for i in range(3,10)),
                      *("%.4f"%mean(r[i]/r[14] for r in g) for i in (15,16)))
            if t==4096:
                for k in (2,3,4,5):
                    compare("census open minus "+names[k],[a[3]-b[3] for a,b in zip(groups[0],groups[k])])
    print("Extended open runs")
    series=[[long[s,0,t] for t in range(512,32769,512)] for s in seeds]
    for s,g in zip(seeds,series):
        assert g[1]==short[s,0,1024] and g[7]==short[s,0,4096]
        for a,b in zip(g,g[1:]):
            assert a[8]>=b[8] and all(a[i]<=b[i] for i in (4,5,6,7,10,14,15,16,18,19))
            if not a[3]:
                assert not b[3] and a[13]==b[13]
    final=[g[-1] for g in series]
    print("alive",sum(r[3]>0 for r in final),"single founder remaining",sum(r[8]==1 for r in final))
    print("births",sum(r[5] for r in final),"deaths",sum(r[6] for r in final),
          "actions",sum(r[14] for r in final),"edits",sum(r[7] for r in final))
    print("final population",sum(r[3] for r in final),"deepest living",max(r[9] for r in final))
    print("both at end",sum(map(both,final)),"both at every late census",
          sum(all(map(both,g[7:])) for g in series))
    print("both at >=10% each at every late census",
          sum(all(r[3] and min(r[20],r[24])*10>=r[3] for r in g[7:]) for g in series))
    for j in range(5):
        print("affinity",j,"alive",sum(r[20+j] for r in final),
              "cumulative portions A B",*(sum(r[i] for r in final) for i in (25+2*j,26+2*j)))


if __name__=="__main__":
    report(load(sys.argv[1]),load(sys.argv[2]))
