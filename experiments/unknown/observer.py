"""A stand-alone learner. Input consists only of public dimensions and observations."""
import json
import random
import sys
from itertools import combinations, product


def project(row, i, offsets):
    return tuple(row[(i+d)%len(row)] for d in offsets)


def fit(samples, offsets):
    rule = {}
    for before, after in samples:
        for i,y in enumerate(after):
            key = project(before,i,offsets)
            if rule.setdefault(key,y)!=y:
                return None
    return rule


def infer(samples, required, size):
    # Search by arity. Contradictions falsify an entire coordinate projection.
    optional = [i for i in range(-size//2+1,size//2+1) if i not in required]
    if len(required)>4:
        return None
    for extra in range(4-len(required)+1):
        for axes in combinations(optional,extra):
            offsets = sorted(required.union(axes))
            rule = fit(samples,offsets)
            if rule is not None:
                return offsets,rule
    return None


def identities(outputs,arity,colors):
    """Enumerate two-variable terms. Colliding tables suggest equations."""
    if arity<2:
        return []
    def apply(args):
        idx=0
        for bit in args:
            idx=idx*colors+bit
        return outputs[idx]
    expressions={}
    answers=[]
    for mask in product((0,1), repeat=arity):
        if len(set(mask))<2:
            continue
        table=tuple(apply([pair[i] for i in mask]) for pair in product(range(colors), repeat=2))
        if table in expressions:
            answers.append([expressions[table],list(mask)])
        else:
            expressions[table]=list(mask)
    return answers


def learn(size, colors, budget, strategy, read):
    rng = random.Random(1701)
    draw = lambda: [rng.randrange(colors) for _ in range(size)]
    samples = []
    required = set()
    possible = True
    model = None
    while len(samples)<budget:
        step = len(samples)
        changed = None
        row = draw()
        if strategy in ("active", "coverage"):
            if strategy=="active" and step<8 and step%2:
                # A single-site intervention identifies any outputs it changes.
                row = samples[-1][0].copy()
                changed = rng.randrange(size)
                row[changed] = (row[changed]+1)%colors
            elif step >= (8 if strategy=="active" else 3) and possible:
                # Earlier rejected projections stay rejected as evidence grows.
                if model is not None:
                    offsets, _ = model
                    updated = fit(samples, offsets)
                    model = (offsets, updated) if updated is not None else None
                if model is None:
                    model = infer(samples, required, size)
                possible = model is not None
                if possible:
                    offsets,rule = model
                    # Prefer rows covering the most unmeasured contexts.
                    if len(rule)<colors**len(offsets):
                        def gain(r):
                            keys = {project(r,i,offsets) for i in range(size)}
                            return len(keys.difference(rule))
                        row = max([row]+[draw() for _ in range(31)],key=gain)
        observed = read(row)
        if changed is not None:
            for i,(a,b) in enumerate(zip(samples[-1][1],observed)):
                if a!=b:
                    required.add((changed-i+size//2)%size-size//2)
        samples.append((row,observed))
    model = infer(samples,required,size)
    if model is None:
        return {"status":"contradicted"}
    offsets,rule = model
    if len(rule)!=colors**len(offsets):
        return {"status":"incomplete","offsets":offsets,"seen":len(rule)}
    outputs=[rule[k] for k in product(range(colors),repeat=len(offsets))]
    return {"status":"proposed","offsets":offsets,"outputs":outputs,
            "identities":identities(outputs,len(offsets),colors)}


def deny_external(event,args):
    if event=="open" or event.startswith(("os.","socket.","subprocess.","ctypes.")):
        raise RuntimeError("external access unavailable during observation")


if __name__=="__main__":
    sys.addaudithook(deny_external)
    def read(row):
        print(json.dumps({"set":row}),flush=True)
        return json.loads(input())
    for line in sys.stdin:
        print(json.dumps(learn(*json.loads(line),read)),flush=True)
