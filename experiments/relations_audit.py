"""Reconstruct local encounters from an event stream, without simulator state."""
from collections import Counter
import subprocess
import sys
from relations_report import read,seeds


def neighbor(p,d):
    return ((p//12+(d==2)-(d==0))%12)*12+(p%12+(d==1)-(d==3))%12


def audit(stream,r):
    living={}
    parents={}
    gifts=Counter()
    trades=Counter()
    counts=Counter()
    amounts=Counter()
    last=0
    kin=0
    for line in stream:
        t,kind,a,b,p,v=line.split(",")
        t,a,b,p,v=int(t),int(a),int(b),int(p),int(v)
        assert last<=t<=409600 and 0<=p<144
        last=t
        counts[kind]+=1
        amounts[kind]+=v
        if kind=="B":
            assert a==counts[kind] and v==256
            if b:
                assert p in [neighbor(living[b],d) for d in range(4)]
            else:
                assert a<=64 and t==0
            parents[a]=b
            living[a]=p
        elif kind=="M":
            assert 0<=v<4 and neighbor(living[a],v)==p
            living[a]=p
        elif kind=="D":
            assert living.pop(a)==p
        elif kind=="S":
            assert living[a]==p and 0<v<=48
        else:
            assert a!=b and living[a]==living[b]==p
            if kind=="G":
                assert v==32
                gifts[a,b]+=1
                kin+=int(parents[a]==b or parents[b]==a or (parents[a]!=0 and parents[a]==parents[b]))
            elif kind=="T":
                assert 16<=v<=48
                trades[min(a,b),max(a,b)]+=1
            else:
                assert (kind=="R" and 0<v<=128) or (kind=="X" and not v)
    assert len(living)==r["living"] and counts["B"]==64+r["births"]
    assert kin==r["kinGifts"] and counts["R"]+counts["X"]==r["raids"]
    for k,name in zip("MDGTX",("moves","deaths","gifts","trades","blocked")):
        assert counts[k]==r[name]
    for k,name in zip("RSTD",("stolen","scavenged","tradeGain","deposited")):
        assert amounts[k]==r[name]
    pairs={(min(a,b),max(a,b)) for a,b in gifts}
    return [len(pairs),sum((b,a) in gifts and (a,b) in gifts for a,b in pairs),
            len(trades),sum(n>=2 for n in trades.values()),max(trades.values(),default=0)]


if __name__=="__main__":
    data=read(sys.argv[1])
    print("seed gift_pairs two_way_gift_pairs trade_pairs repeated_trade_pairs max_trades")
    for seed in seeds:
        with subprocess.Popen([sys.argv[2],"trace","0",str(seed),"4096"],
                              stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True) as proc:
            results=audit(proc.stdout,data[seed,0,4096])
            assert proc.wait()==0
        print(seed,*results,flush=True)
