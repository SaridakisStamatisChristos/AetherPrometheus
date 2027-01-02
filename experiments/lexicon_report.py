"""Validate all experimental arms and compare whole-world rates."""
import csv
from islands_report import compare

names = 'full v38 mute frozen noise single ephemeral private'.split()
data = {}
for line in csv.reader(open('lexicon.csv')):
    r = list(map(int,line))
    s,m,t = r[:3]
    assert len(r)==284 and min(r)>=0
    assert sum(r[28:])==r[10]<=r[8]
    assert r[12]-r[26]==r[15]-r[16]
    assert r[22]<=r[23]<=r[10] and r[21]<=r[20]
    assert r[17]<=r[27]<=r[10] and r[14]<=r[13]
    if m in (1,2):
        assert not any(r[9:])
    if m==3:
        assert r[11]==r[12] and r[17]==0
    if m in (3,5,7):
        assert r[14]==0
    if m==6:
        assert r[20]==0
    if m==7:
        assert r[19]==r[23]==0
    assert (s,m,t) not in data
    data[s,m,t] = r
assert len(data)==16896
forks = {}
for line in csv.reader(open('branches39.csv')):
    k,*r = map(int,line)
    s,m,t = r[:3]
    if (k==0 and t%128==0) or t==2048:
        assert r==data[s,0,t]
    forks[s,k,t] = r
assert len(forks)==1344


def gain(r):
    return (r[12]-r[11])/r[10] if r[10] else 0


for base in (291000,292000):
    seeds = range(base,base+24)
    print('Panel',base,'totals at 4096')
    print('arm living births trades loans shared encounters coined heard context hits requests replies fixed broken flips trained copied reads dead-writer post-origin relayed max-depth predicted first-hits revised')
    arms = [[data[s,m,4096] for s in seeds] for m in range(8)]
    for name,rows in zip(names,arms):
        print(name,*[(max if i==24 else sum)(r[i] for r in rows) for i in range(3,28)])
    compare('full gain',list(map(gain,arms[0])))
    for m in (4,5,6,7):
        compare('gain full minus '+names[m],[gain(x)-gain(y) for x,y in zip(arms[0],arms[m])])
    compare('repair net per world',[x[15]-x[16] for x in arms[0]])
    compare('trades full minus mute',[x[5]-y[5] for x,y in zip(arms[0],arms[2])])
    print('surviving at 16384',sum(data[s,0,16384][3]>0 for s in seeds))
    for k,name in enumerate(('control','erase','rotate','reset')):
        for end in (2052,2064,2112,2176,2560,4096):
            diffs = [[x-y for x,y in zip(forks[s,k,end],forks[s,k,2048])] for s in seeds]
            print(name,end,'heard context hits flips',*(sum(r[i] for r in diffs) for i in (10,11,12,17)))
            if k and end==2052:
                compare(name+' gain minus control',[gain(r)-gain([x-y for x,y in zip(
                    forks[s,0,end],forks[s,0,2048])]) for s,r in zip(seeds,diffs)])
