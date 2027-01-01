"""One world per replicate. Report intervention outcomes and sampled succession."""
import csv
from statistics import mean
import sys
from islands_report import compare

names = "community isolated peace no-gifts no-trade no-carrion masked no-follow stable frozen".split()
bases = (231000,232000)
seeds = [base+i for base in bases for i in range(24)]
fields = """seed mode time living births deaths deepest roots single A B actions moves
energy earned spent carrion meetings kin matched relatedMatch repeats gifts kinGifts
raids blocked stolen kills trades tradeGain following copied scavenged deposited
decayed mutual attack defense denominator force0 force1 force2 force3 guard0 guard1
guard2 guard3""".split()


def read(path, fork=False):
    data={}
    with open(path) as file:
        for record in csv.reader(file):
            assert len(record)==len(fields)
            r=dict(zip(fields,map(int,record)))
            key=r["seed"],r["mode"],r["time"]
            assert key not in data
            n=r["living"]
            assert n==64+r["births"]-r["deaths"]
            assert n==sum(r["force"+str(i)] for i in range(4))==sum(r["guard"+str(i)] for i in range(4))
            assert n>=r["roots"] and n>=r["A"]+r["B"] and n>=r["single"]
            assert r["energy"]+r["carrion"]==16384+r["earned"]-r["spent"]
            assert r["carrion"]+r["decayed"]+r["scavenged"]==r["deposited"]
            assert r["kills"]<=r["raids"]-r["blocked"] and r["kills"]<=r["deaths"]
            assert r["gifts"]+r["raids"]+r["mutual"]<=r["meetings"]
            assert r["trades"]<=r["mutual"] and r["copied"]<=r["moves"]
            assert r["relatedMatch"]<=min(r["kin"],r["matched"])
            if not fork:
                for k,metric in enumerate(["","meetings","raids","gifts","trades","deposited","matched","following"]):
                    if k and r["mode"]==k:
                        assert r[metric]==0
            data[key]=r
    return data


def divide(x,y):
    return round(x/y,5) if y else "NA"


def report(main,forks,long):
    assert (len(main),len(forks),len(long))==(3840,2160,1536)
    for s in seeds:
        for t in range(512,4097,512):
            assert main[s,0,t]==long[s,0,t]
        for k in range(1,10):
            start=forks[s,k,2048].copy()
            start["mode"]=0
            assert start==main[s,0,2048]
    print("Cumulative counts per world at 4096")
    metrics="living births deaths roots meetings gifts raids blocked kills trades copied scavenged".split()
    print("arm alive",*metrics)
    for k,name in enumerate(names):
        g=[main[s,k,4096] for s in seeds]
        print(name,sum(r["living"]>0 for r in g),*(round(mean(r[m] for r in g),2) for m in metrics))
    for base in bases:
        print("Panel",base,"community minus alternative, mean of four post-switch censuses")
        for group,label in [(main,"from birth"),(forks,"switched")]:
            for k,name in enumerate(names[1:],1):
                compare(label+" "+name,[mean(main[s,0,t]["living"]-group[s,k,t]["living"]
                        for t in range(2560,4097,512)) for s in range(base,base+24)])
    print("Extended community totals")
    g=[long[s,0,16384] for s in seeds]
    def total(key):
        return sum(r[key] for r in g)
    print("surviving",sum(r["living"]>0 for r in g))
    for k in fields[3:6]+fields[11:13]+fields[17:36]:
        print(k,total(k))
    print("kin share of meetings / tag matches / gifts",
          divide(total("kin"),total("meetings")),divide(total("relatedMatch"),total("matched")),
          divide(total("kinGifts"),total("gifts")))
    print("time live A B raids/1000 actions trades/1000 actions mean force guard current-v-past past-v-current")
    for t in range(512,16385,512):
        g=[long[s,0,t] for s in seeds]
        def delta(k):
            return total(k)-(sum(long[s,0,t-512][k] for s in seeds) if t>512 else 0)
        print(t,*(round(total(m)/48,3) for m in ["living","A","B"]),
              *(divide(delta(m)*1000,delta("actions")) for m in ["raids","trades"]),
              *(divide(sum(i*total(m+str(i)) for i in range(4)),total("living")) for m in ["force","guard"]),
              *(divide(total(m),total("denominator")) for m in ["attack","defense"]))


if __name__=="__main__":
    report(read(sys.argv[1]),read(sys.argv[2],True),read(sys.argv[3]))
