"""Fresh seeds. Stop at the last complete study within 6,000 sensor reads."""
from collections import Counter
import json
from frontier import Frontier
from questions import START,shape
from discovery import unpack


def core(p):
    terms = shape(p)
    if not terms:
        return ()
    a = min(x for x,y in terms)
    b = min(y for x,y in terms)
    normalized = sorted((x-a,y-b) for x,y in terms)
    return min(tuple(normalized),tuple(sorted((y,x) for x,y in normalized)))

for policy in ("random","frontier","economical"):
    total = Counter()
    for seed in [19,83,199,521,1033,4111,9241,20231]:
        lab = Frontier(":memory:",seed,policy)
        run = Counter()
        cores = {core(p) for p in START}
        while True:
            lab.advance()
            n,new,distinct,method,target,move = lab.db.execute(
                "SELECT json_array_length(readings),novel,exact_new,method,target,move FROM studies WHERE id=?",
                (lab.age,)).fetchone()
            if run["reads"]+n > 6000:
                break
            run.update(reads=n,structures=new,distinct=distinct,attempts=1)
            run[method]+=1
            if new:
                run[move]+=1
                signature=core(unpack(json.loads(target)))
                run["cores"]+=int(signature not in cores)
                cores.add(signature)
        total.update(run)
        print("HELD",seed,policy,run["structures"],flush=True)
        lab.db.close()
    print("COST TOTAL",policy,dict(total),flush=True)
