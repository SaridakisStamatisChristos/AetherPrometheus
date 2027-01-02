"""Reconstruct episodes, route lengths, agreements and probe outcomes from events."""
from collections import Counter
import csv
import json
from pathlib import Path


def distance(p,q):
    x,y=abs(p%12-q%12),abs(p//12-q//12)
    return min(x,12-x)+min(y,12-y)


active={}
live=set(range(1,65))
pairs={}
probes={}
settle={}
counts=Counter()
records={}
for line in csv.reader(open('intentions41.csv')):
    op=line.pop(1)
    t,a,p,x,y,z,w,v=map(int,line)
    counts[op]+=1
    if op=='B':
        assert a not in live and x in live
        live.add(a)
        continue
    assert a in live
    if op=='D':
        live.remove(a)
        assert a not in active
        probes.pop(a,None)
    elif op=='G':
        assert a not in active and x!=p and distance(p,x)==distance(p,y)
        if z>=0:
            assert z not in (p,x) and distance(p,z)+distance(z,x)==distance(p,x)
        if w:
            assert w in active and active[w]['goal']==x and w not in pairs
            pairs[a]=pairs[w]=[]
            counts['joined']+=1
        active[a]=dict(id=a,start=t,origin=p,goal=x,mirror=y,via=z,partner=w,expected=v,path=[])
    elif op=='A':
        assert z==active.get(a,{}).get('goal',-1)
        if z>=0:
            route=active[a]['path']
            assert distance(route[-1][1] if route else active[a]['origin'],p)<=1
            route.append([t,p,x,y,w])
        counts['overrides']+=x!=y
        if a in settle:
            stamp,energy,delta=settle.pop(a)
            assert stamp==t and max(-256,min(256,w-energy))==delta
        if a in probes and len(probes[a])==1 and len(probes[a][0])==2:
            b,e=probes[a][0]
            probes[a][0]=(b,e,max(-256,min(256,w-e)))
        if v==1:
            probes[a]=[(int(y!=0),w)]
        elif v==3:
            assert probes[a][0][0]!=int(y!=0)
            probes[a].append((int(y!=0),w))
    elif op=='T':
        one,two=probes.pop(a)
        assert one[0]==y and two[0]!=y
        assert one[2]==z
        settle[a]=(t,two[1],w)
        contrast=z-w if y else w-z
        assert (contrast>0)-(contrast<0)==v
    elif op=='E':
        record=active.pop(a)
        route=record['path']
        assert record['goal']==x and len(route)==z+(y==3) and y in (1,2,3)
        if y!=3:
            assert (p==x)==(y==1)
        if a in pairs:
            results=pairs.pop(a)
            results.append(y)
            counts['dual']+=results==[1,1]
        counts[y]+=1
        if y==1:
            assert distance(route[-1][1],p)<=1
            counts['one step']+=z==1
            counts['long']+=z>=8
            counts['distant']+=distance(record['origin'],x)>=3
            counts['loss']+=w<0
            counts['via']+=record['via'] in {r[1] for r in route}
            counts['below expectation']+=w<record['expected']
        record.update(end=t,delta=w,outcome=y,final=p)
        for label,eligible in [('Reached',y==1),('Abandoned',y==2),('Shared',y==1 and v==2),
                               ('Negative expectation',y==1 and record['expected']<0),
                               ('Via waypoint',y==1 and record['via']>=0)]:
            if eligible and (label not in records or z>len(records[label]['path'])):
                records[label]=record
    else:
        raise ValueError(op)

row=list(map(int,Path('census41.csv').read_text().split(',')))
assert not settle
assert row[:3]==[311000,0,4096] and row[3]==len(live) and row[7]==len(active)
for k,i in [('G',8),(1,9),(2,10),(3,11),('long',15),('distant',16),('via',17),
            ('loss',18),('below expectation',19),('dual',21),('T',24),('joined',32),
            ('A',40),('overrides',41)]:
    assert counts[k]==row[i],(k,counts[k],row[i])
print('Seed 311000 through 4096')
for k,n in counts.items():
    print(k,n)
print('Longest examples, IDs, start, end, goal, decisions, energy change')
for label,r in records.items():
    print(label,r['id'],r['start'],r['end'],r['goal'],len(r['path']),r['delta'])
Path('journeys41.json').write_text(json.dumps(records))
