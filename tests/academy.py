"""Generate unlabeled dynamics, then score full partitions in a separate process."""
import sys
from collections import defaultdict, Counter
from itertools import product
from pathlib import Path
from random import Random
from subprocess import check_output
from tempfile import TemporaryDirectory

states = list(product(range(-3,4),repeat=2))
binary = "target/release/examples/academy"

def make(seed, family, transforms):
    rng = Random(seed)
    groups = defaultdict(list)
    for i, (x,y) in enumerate(states):
        p = [x,y]
        for axis,sign,wrap in transforms:
            v = p[axis]+sign*p[1-axis]
            p[axis] = (v+3)%7-3 if wrap else max(-3,min(3,v))
        u,v = p
        energy = [u*u+v*v,abs(u)+abs(v),max(abs(u),abs(v)),u*v][family]
        groups[energy].append(i)
    transition = list(range(49))
    labels = [0]*49
    for level, members in enumerate(groups.values()):
        rng.shuffle(members)
        for i,j in zip(members,members[1:]+members[:1]):
            transition[i] = j
            labels[i] = level
    return " ".join(map(str,transition)),labels

def invoke(mode, graph, data):
    return check_output([binary,mode,graph],input="\n".join(d[0] for d in data),text=True)

train = [make(i,i%3,[] if i<36 else [(0,1,True)]) for i in range(72)]
with TemporaryDirectory() as folder:
    graph = Path(folder)/"academy.graph"
    print(invoke("train",graph,train))
    edges = Counter(line.split()[0] for line in graph.read_text().splitlines())
    print("GRAPH",dict(edges))
    assert edges["derived"] and edges["refutes"] and edges["supports"] and edges["disagrees"]
    frozen = graph.read_bytes()
    for suite, families, transforms in [
        ("replication",range(3),[[]]),
        ("shears",range(3),[[(a,s,w)] for a,s,w in product(range(2),[-1,1],[False,True]) if (a,s,w)!=(0,1,True)]),
        ("nested",range(3),[[(1,s,w),(0,1,True)] for s,w in product([-1,1],[False,True])]),
        ("unseen_product",[3],[[],[(1,1,True)]])]:
        test = [make(10000+i,f,t) for t in transforms for f in families for i in range(8)]
        score = Counter()
        conserved = Counter()
        lines = invoke("test",graph,test).splitlines()
        assert len(lines)==4*len(test)
        for index,line in enumerate(lines):
            name,cost,signature = line.split(" ")
            assert int(cost)<=7
            mapping, expected = test[index%len(test)]
            if signature:
                predicted = list(map(int,signature.split(",")))
                score[name] += predicted==expected
                if suite=="unseen_product" and index%len(test)>=8:
                    assert predicted!=expected
                conserved[name] += all(predicted[i]==predicted[j] for i,j in enumerate(map(int,mapping.split())))
        print("ACADEMY",suite,len(test),*(f"{n}={score[n]}/{conserved[n]}" for n in ("base","strategy","memory","both")))

        if suite in ("shears","nested"):
            assert score["both"] > score["base"] and score["memory"] > 0
        if suite == "unseen_product":
            assert score["both"] < len(test)
    assert frozen==graph.read_bytes()
    if len(sys.argv)>1:
        with Path(sys.argv[1]).open("xb") as out:
            out.write(frozen)
