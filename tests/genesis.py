"""Generate private label systems, verify the exported semantics, score frozen predictions."""
from collections import Counter, defaultdict
from itertools import product
from random import Random
from subprocess import check_output
import sys

states = range(13)
actions = [tuple(f(x) for x in states) for f in (
    lambda x:min(12,x+1),lambda x:max(0,x-1),lambda x:12-x,
    lambda x:x//2,lambda x:min(12,x*2),lambda x:min(12,x+3),
    lambda x:max(0,x-3))]
def then(a,b):
    return tuple(b[x] for x in a)
def read(s):
    return tuple(map(int,s.split(",")))
def line(v):
    return " ".join(map(str,v))

def culture(rng,indices):
    labels = rng.sample(states,13)
    edges = list(zip(labels,labels[1:]))
    rng.shuffle(edges)
    rng.shuffle(indices)
    rows = [line(e) for e in edges]
    for i in indices:
        rows.append(line(labels[actions[i][labels.index(x)]] for x in states))
    return rows, [actions[i] for i in indices]

def targets():
    seen = set(actions)
    for i,j in product(range(5),repeat=2):
        seen.add(then(actions[i],actions[j]))
    cases = []
    rng = Random(8801)
    for label, alphabet in [("local",5),("mixed",7)]:
        start = len(cases)
        for _ in range(5000):
            v = tuple(states)
            for _ in range(rng.randint(3,8)):
                v = then(v,actions[rng.randrange(alphabet)])
            if v not in seen and len(set(v))>1:
                seen.add(v)
                cases.append((label,v))
            if len(cases)==start+64:
                break
        assert len(cases)==start+64
    for a,b in product(range(2,7),range(1,10)):
        v = tuple(min(12,(x*x+b)//a) for x in states)
        if v not in seen:
            cases.append(("nonlinear",v))
            seen.add(v)
    return cases

cases = targets()
counts = Counter()
scores = defaultdict(Counter)
distinct = set()
all_proofs = set()
trace = []
for seed in range(1,17):
    rng = Random(seed)
    inp = [str(seed)]
    primitives = {}
    for prefix,indices in [("A",[0,1,2,3,4]),("B",[2,3,4,5,6])]:
        rows, values = culture(rng,indices)
        inp += rows
        primitives.update({prefix+str(i):v for i,v in enumerate(values)})
    inp += [line(v) for _,v in cases]
    raw = check_output(["target/release/examples/genesis"],input="\n".join(inp),text=True)
    trace.append(f"lineage {seed}\n"+raw)
    symbols = {}
    cursor = Counter()
    sizes = {}
    def expand(s):
        a,b = s.split(".")
        return then(symbols[a],symbols[b])
    for row in raw.splitlines():
        kind,key,*rest = row.split()
        if kind=="symbol":
            definition,data = rest
            v = read(data)
            assert v == (primitives[key] if definition=="input" else expand(definition))
            symbols[key] = v
            if definition!="input" and v not in actions:
                distinct.add(v)
        elif kind=="claim":
            right,w = rest
            x,y = expand(key),expand(right)
            diffs = [i for i in states if x[i]!=y[i]]
            assert int(w)==(diffs[0] if diffs else 13)
            counts["refuted" if diffs else "verified"]+=1
            if not diffs:
                all_proofs.add(x)
        elif kind=="translate":
            assert symbols[key]==symbols[rest[0]]
            counts["links"]+=1
        elif kind=="size":
            sizes[key] = int(rest[0])
        else:
            assert kind=="forecast" and int(rest[0])<=5
            suite,target = cases[cursor[key]]
            cursor[key]+=1
            out = rest[1]
            status = "unknown" if out=="?" else "hit" if read(out)==target else "wrong"
            scores[key,suite][status]+=1
    assert sizes["matched"]==sizes["shared"]
    assert set(cursor)=={"base","selected","random","matched","random_shared","shared","checked"}
    assert set(cursor.values())=={len(cases)}
    for suite in ("local","mixed","nonlinear"):
        assert scores["checked",suite]["hit"] == scores["shared",suite]["hit"]
        assert scores["checked",suite]["wrong"] <= scores["shared",suite]["wrong"]
print("GENESIS",dict(counts),"new_effects",len(distinct),"identity_effects",len(all_proofs))
for key,tally in scores.items():
    print("GENESIS",*key,tally["hit"],tally["wrong"],tally["unknown"])
assert counts["verified"] and counts["refuted"] and counts["links"] and distinct
if len(sys.argv)>1:
    with open(sys.argv[1],"x") as f:
        f.writelines(trace)
