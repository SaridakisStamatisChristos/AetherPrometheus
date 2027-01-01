"""Whole worlds are the units of comparison. All spatial statistics are passive."""
import csv
from collections import Counter, defaultdict
from islands_report import compare

names = 'full v37 no-records no-recall no-loans no-tokens no-reports no-referral'.split()
bases = (281000, 282000)
seeds = [b+i for b in bases for i in range(24)]
data, forks = {}, {}
for line in csv.reader(open('polity.csv')):
    r = list(map(int, line))
    seed, mode, time, alive, births, deaths = r[:6]
    assert len(r)==180 and alive==64+births-deaths and all(0<=x<=2048 for x in r[36:])
    assert r[6]+r[24]==r[21] and r[7]+r[19]+r[20]==r[18]
    assert r[10]<=r[9] and r[16]<=r[15] and r[26]<=r[25]
    if mode in (1,2):
        assert not any(r[8:17]+r[36:])
    for arm, fields in [(3,[17,28]),(4,[7,18]),(5,[6,21,22]),(6,[25,27]),(7,[15,16])]:
        if mode==arm:
            assert not any(r[i] for i in fields)
    data[seed,mode,time] = r
assert len(data)==16896
for line in csv.reader(open('branches38.csv')):
    k,*r = map(int,line)
    s,m,t = r[:3]
    forks[s,k,t] = r
    control = data[s,0,t]
    if k==0:
        assert r==control
    if t==2048:
        assert r[:36]==control[:36]
        if k==1:
            assert not any(r[36:])
        if k==2:
            assert sorted(r[36:])==sorted(control[36:])
        if k==3:
            assert r[36:]==[1+((x-1)^255) if x else 0 for x in control[36:]]
assert len(forks)==1152

def components(grid):
    todo = {i for i,x in enumerate(grid) if x}
    parts = defaultdict(list)
    while todo:
        i = todo.pop()
        found, queue = {i}, [i]
        while queue:
            p = queue.pop()
            y,x = divmod(p,12)
            for q in (12*y+(x+1)%12,12*y+(x-1)%12,(p+12)%144,(p-12)%144):
                if q in todo and grid[q]==grid[i]:
                    todo.remove(q)
                    found.add(q)
                    queue.append(q)
        parts[grid[i]].append(found)
    return parts

def history(s):
    previous, split, leader = {}, {}, None
    stats = Counter()
    for t in range(128,16385,128):
        grid = data[s,0,t][36:]
        parts = components(grid)
        large = {code for code,groups in parts.items() if max(map(len,groups))>=3}
        stats['coexist'] += len({(c-1)%256 for c in large})>=2
        leaders = [c for c,n in Counter(grid).items() if c and n>=15]
        new = max(leaders,key=grid.count,default=None)
        stats['turnover'] += bool(leader and new and new!=leader)
        leader = new
        for c,groups in parts.items():
            if c in split and any(sum(bool(g & piece) for piece in split[c])>=2 for g in groups):
                stats['rejoined'] += 1
                del split[c]
            for old in previous.get(c,[]):
                retained = [g & old for g in groups if g & old]
                if len(retained)>1 and len(old)>=3:
                    stats['split'] += 1
                    split[c] = retained
        previous = parts
    return stats

for base in bases:
    panel = range(base,base+24)
    print('Panel',base,'totals across 24 seeds at 4096')
    print('arm alive copies legacy joint permits refusals referrals reversals loans repaid trades mismatches signal-effect memory-effect same-mark-links shared')
    for m,name in enumerate(names):
        rows = [data[s,m,4096] for s in panel]
        print(name,*(sum(r[i] for r in rows) for i in (3,9,10,12,13,14,15,16,18,19,22,26,27,28,29,34)))
    for m in range(1,8):
        compare('shared full minus '+names[m], [data[s,0,4096][34]-data[s,m,4096][34] for s in panel])
    stats = [history(s) for s in panel]
    print('16384 survivors',sum(data[s,0,16384][3]>0 for s in panel))
    for k in ('coexist','turnover','split','rejoined'):
        print(k,sum(x[k] for x in stats),'worlds',sum(x[k]>0 for x in stats))
    for k,name in enumerate(('control','erase','relocate','invert')):
        for t in (2048,2176,2304,2560,3072,4096):
            grids = [forks[s,k,t][36:] for s in panel]
            print(name,t,'occupied',sum(bool(x) for g in grids for x in g),
                  'same nonempty code as control',sum(bool(x) and x==y for s,g in zip(panel,grids)
                  for x,y in zip(g,data[s,0,t][36:])))
        if k:
            compare('shared '+name+' minus control', [forks[s,k,4096][34]-data[s,0,4096][34] for s in panel])
