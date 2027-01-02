"""Audit predictions against future reveals and reconstruct novel pair encounters."""
import csv
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

from islands_report import compare


def audit(row, binary):
    seed = row[0]
    cmd = [binary, 'trace', str(row[1]), str(seed), '4096']
    if seed == 291000 and row[1]==0:
        cmd.append('ledger39.csv')
    run = subprocess.run(cmd, capture_output=True, check=True, text=True)
    assert list(map(int, run.stderr.strip().split(','))) == row
    if seed == 291000 and row[1]==0:
        Path('speech39.csv').write_text(run.stdout)
    seen = set()
    eligible = prior_hits = hits = 0
    switches = fixed = broken = heard = transfers = 0
    contexts = defaultdict(Counter)
    # Estimate the extra information in the word, conditional on speech,
    # region and visible context, using only observations strictly before 2048.
    train = defaultdict(Counter)
    test = []
    for line in run.stdout.splitlines():
        t,p,s,l,key,w,reply,base,first,pred,h,flip,origin,depth = map(int,line.split(','))
        c = contexts[l,key]
        assert base == (max(c, key=lambda x:(c[x],-x)) if c else -1)
        c[h] += 1
        if w<0:
            assert first==pred==base and not flip
            continue
        assert origin>0 and (depth>0 or s==origin)
        heard += 1
        switches += flip
        fixed += first!=h and pred==h
        broken += first==h and pred!=h
        transfers += depth>0
        if (s,l) not in seen and base>=0:
            eligible += 1
            prior_hits += base==h
            hits += pred==h
        seen.add((s,l))
        region = int(p%12>=6)+2*(p>=72)
        if t<204800:
            train[region,key,w][h] += 1
            train[region,key,-1][h] += 1
        else:
            test.append((region,key,w,h))
    assert (heard,switches,fixed,broken,transfers)==tuple(row[i] for i in (10,17,15,16,23))
    def choice(c):
        return max(c,key=lambda x:(c[x],-x),default=-1)
    model = {k:choice(c) for k,c in train.items()}
    local = distant = blind = 0
    for r,k,w,h in test:
        fallback = model.get((r,k,-1),-1)
        blind += fallback==h
        local += model.get((r,k,w),fallback)==h
        distant += model.get((r^3,k,w),fallback)==h
    print(row[1],seed,eligible,prior_hits,hits,len(test),blind,local,distant)
    return ((hits-prior_hits)/eligible,(local-blind)/len(test),(local-distant)/len(test))


print('arm seed new-pairs prior learned held-out context local opposite')
results = {}
for r in csv.reader(open('lexicon.csv')):
    if r[1] in ("0","4") and r[2]=="4096":
        results[int(r[0]),int(r[1])] = audit(list(map(int,r)),sys.argv[1])
for b in (291000,292000):
    print('panel', b)
    for i,name in enumerate(('new pair gain','held-out word gain','local minus opposite')):
        compare(name,[results[s,0][i] for s in range(b,b+24)])
    compare('new pair gain minus noise',[results[s,0][0]-results[s,4][0] for s in range(b,b+24)])
