"""Reconstruct forecasts and delayed references independently of the simulator."""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

born = {i:0 for i in range(1,65)}
dead = {}
for t,op,a,*rest in csv.reader(open('ledger40.csv')):
    if op=='B':
        born[int(a)]=int(t)
    elif op=='D':
        dead[int(a)]=int(t)

last, sources = {}, {}
votes = defaultdict(lambda:[0]*8)
modes = defaultdict(int)
used = set()
words = set()
totals = Counter()
examples = []
snapshots = {}
reads = None
for op,*line in csv.reader(open('thoughts40.csv')):
    r = list(map(int,line))
    t,a,p = r[:3]
    assert born[a]<=t
    if op=='R':
        _,_,_,writer,when,site,truth,decoded,n,*symbols = r
        assert writer!=a and site!=p and 0<=t-when<=3200
        assert sources[writer,when]==(p,site,truth)
        assert len(symbols)==3*n and 1<=n<=8
        parts = tuple(symbols[::3])
        meaning = 0
        for mask in symbols[1::3]:
            assert mask and not meaning&mask
            meaning |= mask
        assert meaning==decoded
        totals['reads'] += 1
        totals['exact'] += decoded==truth
        if n>1 and (p,parts) not in used and all((p,v) in words for v in parts):
            totals['recombined'] += 1
            totals['exact recombination'] += decoded==truth
        used.add((p,parts))
        words.update((p,v) for v in parts)
        if dead.get(writer,t)<born[a]:
            totals['writer died before reader birth'] += 1
            if decoded==truth and n>1:
                examples.append((t-when,t,a,p,writer,when,site,truth,parts))
        reads = (t,a,p)
        snapshots[p]=r
        continue
    assert op=='P'
    _,_,_,x,c,stay,go,base,action,pred,simple,deep,chosen = r
    assert reads is None or reads==(t,a,p)
    reads = None
    if a in last:
        site,previous,forecast,key = last[a]
        totals['tested'] += 1
        totals['model errors'] += (x^forecast).bit_count()
        totals['persistence errors'] += (x^previous).bit_count()
        if site!=p:
            sources[a,t]=(p,site,previous)
        for i in range(8):
            votes[key][i]+=1 if x>>i&1 else -1
            if votes[key][i]>0:
                modes[key]|=1<<i
            elif votes[key][i]<0:
                modes[key]&=~(1<<i)
    for k,y in enumerate((stay,go)):
        assert y==modes.get((a,c,k),x)
    assert pred==(go if action else stay)
    last[a]=(p,x,pred,(a,c,int(bool(action))))
    totals['changed'] += action!=base

assert reads is None
row = list(map(int,Path('census40.csv').read_text().split(',')))
assert row[:3]==[301000,0,4096]
for i,name in [(9,'tested'),(10,'persistence errors'),(11,'model errors'),(21,'reads'),(23,'exact'),(33,'changed')]:
    assert totals[name]==row[i]
print('Seed 301000 through 4096')
for k,v in sorted(totals.items()):
    print(k,v)
print('Oldest exact multiform read after nonoverlapping lives')
print('age time reader board writer written source scene forms')
print(max(examples,default=None))
Path('boards40.json').write_text(json.dumps(snapshots))
