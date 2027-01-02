"""One world per replicate. Rates and paired differences are in percentage points."""
import csv
from statistics import mean
from islands_report import compare

names = 'full v39 persistence one-step no-boards scramble atoms passive critic operators both critic-one-step pairs integrated'.split()
data = {}
for path in ('thought.csv','challenge40.csv','grammar40.csv'):
    for line in csv.reader(open(path)):
        r=list(map(int,line))
        s,m,t=r[:3]
        assert len(r)==40 and min(r)>=0
        assert (s,m,t) not in data and m in range(14)
        assert r[8]==r[15]+r[16] and r[17]<=r[16]
        assert r[10]<=8*r[9] and r[11]<=8*r[9]
        assert r[21]<=r[29]<=8*r[21] and max(r[22:29])<=r[21]
        assert r[34]<=r[21] and r[35]<=r[31]
        if m==1:
            assert not any(r[8:])
        if m==2:
            assert r[10]==r[11] and not r[33]
        if m in (3,11):
            assert not r[31]
        if m==4:
            assert not any(r[18:30])
        if m==5:
            assert r[23]==r[24]
        if m==6:
            assert r[19]==r[28]==0
        if m==7:
            assert not r[33]
        data[s,m,t]=r
assert len(data)==26112
for (s,m,t),r in data.items():
    if m==12:
        atomic=data[s,6,t]
        assert (r[21],r[23])==(atomic[21],atomic[23]) and r[29]<=atomic[29]
forks={}
for line in csv.reader(open('branches40.csv')):
    k,*r=map(int,line)
    s,m,t=r[:3]
    if t==2048 or (k==0 and t%128==0):
        assert r==data[s,0,t]
    forks[s,k,t]=r
assert len(forks)==1344


def benefit(r):
    return 100*(r[10]-r[11])/(8*r[9]) if r[9] else 0


def exact(r):
    return 100*r[23]/r[21] if r[21] else 0


for b in (301000,302000):
    seeds=range(b,b+24)
    arms=[[data[s,m,4096] for s in seeds] for m in range(14)]
    print('Panel',b,'through 4096')
    print('mode gain_pp exact_pct alive births moves tested persistence_errors errors hypotheses revisions categories generalized signs chunks writes reads multi exact shifted dead_writer reused dead_inventor chunk_reads alternatives review_changes commands message_changes review_commands')
    for m,rows in enumerate(arms):
        print(names[m],round(mean(map(benefit,rows)),5),round(mean(map(exact,rows)),5),
              *(sum(r[i] for r in rows) for i in (3,4,5,9,10,11,13,14,15,17,18,19,20,21,22,23,24,25,26,27,28,30,31,33,34,35)))
    for m in (0,8,9,10,11,12,13):
        compare(names[m]+' forecast gain',list(map(benefit,arms[m])))
    for m,n in ((8,0),(0,3),(8,11),(13,12)):
        compare(names[m]+' minus '+names[n]+' gain',[benefit(x)-benefit(y) for x,y in zip(arms[m],arms[n])])
    for m in (5,6,9):
        compare('full minus '+names[m]+' reconstruction',[exact(x)-exact(y) for x,y in zip(arms[0],arms[m])])
    for m in (6,12,13):
        print(names[m],"symbols per read",round(mean(r[29]/r[21] for r in arms[m]),5))
    compare("pairs minus atoms exact",[exact(x)-exact(y) for x,y in zip(arms[12],arms[6])])
    compare('full minus passive births',[x[4]-y[4] for x,y in zip(arms[0],arms[7])])
    print('surviving at 16384',sum(data[s,0,16384][3]>0 for s in seeds))
    for k,name in enumerate(('control','erase','swap','rotate')):
        for end in (2052,2064,2112,2176,2560,4096):
            rows=[[x-y for x,y in zip(forks[s,k,end],forks[s,k,2048])] for s in seeds]
            print(name,end,'gain',round(mean(map(benefit,rows)),5),'reads exact changes',
                  *(sum(r[i] for r in rows) for i in (21,23,34)))
