"""Audit deterministic histories and compare seed-level census means."""
import csv
from statistics import mean
import sys
from islands_report import compare

names="full fixed-length static-weights deaf no-works no-wires fixed-rate quiet".split()
fields="""seed arm time live births deaths depth actions nodes lengths rate learned
insert delete point retained families largest updates broadcasts heard signal_effect
learning_effect builds converted legacy built steers A B kills gifts trades""".split()
seeds=[base+i for base in (241000,242000) for i in range(24)]


def read(path, fork=False):
    data={}
    with open(path) as f:
        for record in csv.reader(f):
            assert len(record)==len(fields)
            r=dict(zip(fields,map(int,record)))
            n,k=r["live"],r["arm"]
            key=r["seed"],k,r["time"]
            assert key not in data and min(r.values())>=0
            assert n==64+r["births"]-r["deaths"]
            assert n<=r["nodes"]<=64*n and n>=r["A"]+r["B"]
            assert r["retained"]<=r["insert"]+r["delete"]<=r["births"]
            assert r["learned"]<=r["nodes"] and r["largest"]<=n
            assert r["signal_effect"]<=r["heard"]<=r["actions"]
            assert r["legacy"]<=r["converted"] and r["built"]<=144
            if k==6:
                assert r["rate"]==4*n
            if not fork:
                if k==1:
                    assert r["nodes"]==6*n and r["insert"]==r["delete"]==0
                if k in (2,5):
                    assert r["updates"]==r["learning_effect"]==0
                if k in (3,7):
                    assert r["heard"]==0
                if k==4:
                    assert r["builds"]==r["converted"]==0
                if k==7:
                    assert r["broadcasts"]==0
            data[key]=r
    return data


def report(main,forks):
    assert len(main)==4224 and len(forks)==1536
    for s in seeds:
        assert forks[s,0,2560]==main[s,0,2560]
        for k,metric in enumerate(["","insert","updates","heard","builds","updates","", "broadcasts"]):
            if metric:
                assert forks[s,k,2560][metric]==main[s,0,2048][metric]
        assert forks[s,1,2560]["delete"]==main[s,0,2048]["delete"]
    print("Census means and cumulative counts per world")
    print("time arm survivors population nodes/body mutation_probability lengths retained signal_effect learning_effect legacy")
    for t in (512,4096,8192,16384):
        for k,name in enumerate(names):
            if t>4096 and k:
                continue
            group=[main[s,k,t] for s in seeds]
            live=sum(r["live"] for r in group)
            print(t,name,sum(r["live"]>0 for r in group),round(live/48,3),
                  round(sum(r["nodes"] for r in group)/live,4),
                  round(sum(r["rate"] for r in group)/(16*live),5),
                  *(round(mean(r[m] for r in group),3) for m in
                    ("lengths","retained","signal_effect","learning_effect","legacy")))
    for base in (241000,242000):
        print("Panel",base,"full minus control, population")
        for data,label,times in ((main,"from birth",range(2560,4097,512)),
                                 (forks,"switched",range(2176,2561,128))):
            for k,name in enumerate(names[1:],1):
                compare(label+" "+name,[mean(data[s,0,t]["live"]-data[s,k,t]["live"] for t in times)
                                        for s in range(base,base+24)])
    print("Extended totals at 16384")
    for metric in fields[3:]:
        print(metric,sum(main[s,0,16384][metric] for s in seeds))


if __name__=="__main__":
    report(read(sys.argv[1]),read(sys.argv[2],True))
