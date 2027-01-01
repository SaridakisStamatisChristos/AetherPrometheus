"""One independent replicate per world, paired by starting seed."""
import csv
from statistics import mean
import sys
from islands_report import compare

names="durable absent mortal exact no-merge no-carry wire-genes purge".split()
fields="""seed arm time live births deaths attempts portions objects scores dead_makers above12
made copies edits merges drops uses post foreign rediscovered old better worse improved chains
adopted novel depth age imported""".split()
bases=(261000,262000)
seeds=[base+i for base in bases for i in range(24)]


def read(path,transfer=False):
    data={}
    with open(path) as f:
        for record in csv.reader(f):
            v=list(map(int,record))
            if transfer:
                s,k,test=v[:3]
                v=v[3:]
                assert v[:2]==[s+10000,6]
            else:
                s,k=v[:2]
            assert len(v)==len(fields) and min(v)>=0
            r=dict(zip(fields,v))
            key=(s,k,test,r["time"]) if transfer else (s,k,r["time"])
            assert key not in data and r["live"]==64+r["births"]-r["deaths"]
            assert r["objects"]<=144 and r["scores"]<=15*r["objects"]
            assert r["above12"]<=r["objects"] and r["dead_makers"]<=r["objects"]
            assert r["better"]+r["worse"]<=r["uses"]<=r["attempts"]
            assert r["chains"]<=r["improved"]<=r["made"] and r["portions"]<=3*r["attempts"]
            assert all(r[j]<=r["uses"] for j in ("post","foreign","rediscovered","old","adopted","imported"))
            if not transfer:
                assert not r["imported"]
                if k==1:
                    assert not (r["made"] or r["uses"])
                if k==2:
                    assert not (r["dead_makers"] or r["post"])
                if k==3:
                    assert not (r["edits"] or r["merges"] or r["novel"])
                if k in (4,5):
                    assert not r["merges"]
                if k==5:
                    assert not r["copies"]
            elif not test:
                assert not r["imported"]
            data[key]=r
    return data


def metric(r,j):
    if j=="yield":
        return r["portions"]/max(1,r["attempts"])
    if j=="quality":
        return r["scores"]/max(1,r["objects"])
    return r[j]


def report(data,trans):
    assert len(data)==1248 and len(trans)==864
    cols="live yield objects quality above12 made uses post chains adopted".split()
    print("Means across worlds. Empty maps contribute zero quality.")
    print("time arm alive",*cols)
    for t in (512,2048,4096,16384):
        for k,name in enumerate(names):
            if t==16384 and k not in (0,6):
                continue
            g=[data[s,k,t] for s in seeds]
            print(t,name,sum(r["live"]>0 for r in g),*(round(mean(metric(r,j) for r in g),5) for j in cols))
    for k in (0,6):
        g=[data[s,k,16384] for s in seeds]
        print("Extended",names[k],"total and worlds with positive count")
        for j in fields[3:28]:
            print(j,sum(r[j] for r in g),sum(r[j]>0 for r in g))
        print("maximum depth",max(r["depth"] for r in g),"oldest use",max(r["age"] for r in g)/100)
        print("Transfers from",names[k],"mean by recipient")
        for t in (64,256,1024):
            for test,title in enumerate(["empty","intact","rewired"]):
                group=[trans[s,k,test,t] for s in seeds]
                print(t,title,*(round(mean(metric(r,j) for r in group),5) for j in ("live","yield","imported")))
        for base in bases:
            print("Panel",base,"recipient at 256, intact minus control")
            for j in ("live","yield"):
                for test,title in [(0,"empty"),(2,"rewired")]:
                    compare(j+" "+title,[metric(trans[s,k,1,256],j)-metric(trans[s,k,test,256],j)
                                         for s in range(base,base+24)])
    for base in bases:
        print("Panel",base,"durable minus control at 4096")
        for k,name in enumerate(names[1:],1):
            compare("live "+name,[data[s,0,4096]["live"]-data[s,k,4096]["live"]
                                  for s in range(base,base+24)])


if __name__=="__main__":
    report(read(sys.argv[1]),read(sys.argv[2],True))
