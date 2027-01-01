"""Reconstruct custody, obligations and individual record lifetimes."""
from collections import defaultdict, Counter
import csv

import sys, subprocess
from pathlib import Path

def audit(stream, seed, row):
    live = set(range(1, 65))
    loans, wallet, records = {}, {}, {}
    holders = defaultdict(set)
    events = Counter()
    legacy = changed = 0
    examples = []
    delays = []
    for t, op, a, b, p, x, y in csv.reader(stream):
        t, a, b, p, x, y = map(int, (t, a, b, p, x, y))
        events[op] += 1
        assert a in live or op in "BE"
        if op == "B":
            assert a not in live and b in live
            live.add(a)
        elif op == "D":
            live.remove(a)
            assert wallet.pop(a, (0, 0))[0] == x
            assert loans.pop(a, (0, 0))[0] == b
        elif op == "L":
            assert b in live and b not in loans and a != b
            loans[b] = (a, t)
        elif op in "RF":
            lender, start = loans.pop(a)
            assert b == lender
            if op == "R":
                assert b in live and 0 < t-start <= 3200
                delays.append(t-start)
            else:
                assert b not in live or t-start > 3200
        elif op == "I":
            assert a not in wallet and x not in holders
            wallet[a] = (x, 0)
            holders[x].add(a)
        elif op == "T":
            assert b in live and b not in wallet and wallet.pop(a) == (x, y-1)
            wallet[b] = (x, y)
            holders[x].add(b)
        elif op == "W":
            if p not in records or records[p][:3] != (b, x, y):
                assert b == a
                records[p] = (b, x, y, t, set(), set())
            records[p][4].add(a)
        elif op == "E":
            assert records.pop(p)[:3] == (a, x, y)
        elif op == "A":
            assert records[p][:3] == (b, x, y)
            if b not in live:
                legacy += 1
                records[p][5].add(a)
        elif op == "P":
            author, mark, rule, start, writers, readers = records[p]
            if len(writers) >= 2 and readers and not writers.intersection(live) and a not in writers:
                changed += x != y
                examples.append((t-start, p, author, mark, rule, start, t, a, x))
        elif op == "J":
            assert b in live and b != a
        else:
            raise ValueError(op)
    
    
    assert row[:3] == [seed, 0, 4096]
    assert row[3:8] == [len(live), events['B'], events['D'], len(wallet), len(loans)]
    assert row[8:11] == [events['W'], events['A'], legacy]
    assert sum(row[13:15]) == events['P'] and row[15] == events['J']
    assert row[18:20] == [events['L'], events['R']]
    assert row[21:23] == [events['I'], events['T']]
    assert row[36:] == [1+records[p][1]*256+records[p][2] if p in records else 0 for p in range(144)]
    print(seed, len(holders), sum(len(h)>=3 for h in holders.values()),
          max(map(len, holders.values()),default=0), events['L'], len(delays),
          max(delays,default=0), legacy, len(examples), changed, max(examples,default=None))
    return len(examples), changed

print('seed issued circulated max-holders loans repaid max-delay legacy decisions changed longest(age patch author mark rule start decision claimant allowed)')
total = []
for r in csv.reader(open('polity.csv')):
    if r[1:3]!=['0','4096']:
        continue
    seed = int(r[0])
    out = subprocess.run([sys.argv[1],'trace','0',str(seed),'4096'],text=True,capture_output=True,check=True)
    assert out.stderr.strip().split(',')==r
    if seed==281000:
        Path('ledger38.csv').write_text(out.stdout)
    total.append(audit(out.stdout.splitlines(), seed, list(map(int,r))))
assert len(total)==48
for name,values in zip(('post-writer decisions','changed from v37 fallback'),zip(*total)):
    print(name,sum(values),'worlds',sum(v>0 for v in values))
