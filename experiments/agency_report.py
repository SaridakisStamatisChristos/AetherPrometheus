"""One independent replicate per world, including the paired intervention."""
from collections import defaultdict
import csv
from statistics import mean
from islands_report import compare

names='active v40 passive random no-value no-novelty direct no-self solo persist no-trials no-memory horizon familiar neutral passive-horizon'.split()
data={}
for path in ('agency.csv','horizon41.csv'):
    for line in csv.reader(open(path)):
        r=list(map(int,line))
        s,m,t=r[:3]
        assert len(r)==(52 if m>=12 else 44) and min(r)>=0
        assert r[8]==sum(r[9:12])+r[7] and r[13]+r[14]<=r[12]
        assert r[21]<=r[32]<=r[31] and r[24]<=r[38]<=r[37]
        assert r[41]<=r[40] and r[17]<=r[25]<=r[30]
        if m==1:
            assert not any(r[7:])
        if m in (2,15):
            assert not r[41]
        if m==4:
            assert not r[28]
        if m in (5,13):
            assert not r[33]
        if m==6:
            assert r[30]==0
        if m==7:
            assert not r[35]
        if m==8:
            assert not r[31]
        if m==9:
            assert not r[10]
        if m==10:
            assert not r[37]
        if m==11:
            assert not r[8]
        if m>=12:
            assert 0<=r[44]-sum(r[45:48])<=r[7] and max(r[48:])<=r[45]
        assert (s,m,t) not in data
        data[s,m,t]=r
assert len(data)==29184
forks={}
for line in csv.reader(open('branches41.csv')):
    k,*r=map(int,line)
    s,m,t=r[:3]
    if t==2048 or (k==0 and t%128==0):
        assert r==data[s,0,t]
    forks[s,k,t]=r
assert len(forks)==1344

matches=defaultdict(dict)
for line in csv.reader(open('paired41.csv')):
    s,t,k,a,*r=map(int,line)
    assert k not in matches[s,t,a]
    matches[s,t,a][k]=r
population=defaultdict(list)
for (s,t,a),pair in matches.items():
    first,second=pair[0],pair[1]
    assert first[:-2]==second[:-2] and first[0]!=first[1]
    population[s].append(pair)


def rate(r):
    return 100*r[9]/max(1,sum(r[9:12]))


for base in (311000,312000):
    seeds=range(base,base+24)
    arms=[[data[s,m,4096] for s in seeds] for m in range(16)]
    print('Panel',base,'through 4096')
    print('arm mean_completion_pct alive births moves pending started reached abandoned died reached_first mirror_first long distant via loss disappointed joint_arrivals dual probes offers accepted novelty_changed skill_changed via_changed trial_changed overrides')
    for m,rows in enumerate(arms):
        print(names[m],round(mean(map(rate,rows)),4),*(sum(r[i] for r in rows) for i in
            (3,4,5,7,8,9,10,11,13,14,15,16,17,18,19,20,21,24,31,32,33,35,36,39,41)))
    print('First visits: goals reached abandoned died long loss distant via')
    for m in range(12,16):
        print(names[m],*(sum(r[i] for r in arms[m]) for i in range(44,52)))
    for m in (2,3,4,5,6,7,8,9,10):
        compare('completion pp active minus '+names[m],[rate(x)-rate(y) for x,y in zip(arms[0],arms[m])])
    compare('births active minus v40',[x[4]-y[4] for x,y in zip(arms[0],arms[1])])
    compare('first visit completions horizon minus familiar',[x[45]-y[45] for x,y in zip(arms[12],arms[13])])
    print('surviving at 16384',sum(data[s,0,16384][3]>0 for s in seeds))
    for k,name in enumerate(('control','erase','invert','reset')):
        for end in (2052,2064,2112,2176,2560,4096):
            print(name,end,'starts reached abandoned moves',*(sum(forks[s,k,end][i]-forks[s,k,2048][i]
                  for s in seeds) for i in (8,9,10,5)))
    for title,field in [('reach',-2),('alive',-1)]:
        diffs=[]
        totals=[0,0]
        for s in seeds:
            cases=population[s]
            counts=[sum(pair[k][field]==1 for pair in cases) for k in (0,1)]
            diffs.append(100*(counts[0]-counts[1])/len(cases))
            totals=[x+y for x,y in zip(totals,counts)]
        print('matched',title,'cases',sum(len(population[s]) for s in seeds),'on off',*totals)
        compare('paired steering pp '+title,diffs)
    for label,check in [('negative history',lambda r:r[3]<0),('shared',lambda r:r[4]>0),
                        ('eight or more steps',lambda r:r[2]>=8)]:
        cases=[pair for s in seeds for pair in population[s] if check(pair[0])]
        print(label,len(cases),'reached on off',*(sum(pair[k][-2]==1 for pair in cases) for k in (0,1)),
              'alive on off',*(sum(pair[k][-1] for pair in cases) for k in (0,1)))
