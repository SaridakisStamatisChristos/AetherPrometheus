"""Independent, fixed-seed generator. Does not import any learning code."""
from random import Random


def simulate(program, n):
    def run(v):
        for op in program:
            v = dict(u=v+1,d=v-1,x=v+v,h=v//2,r=n-v-1,
                     A=(v*3+1)//4,B=(v*5+2)//3)[op]
            v = min(max(v,0),n-1)
        return v
    return tuple(map(run,range(n)))


def suite(n):
    rng = Random(8809)
    targets = {}
    paired = set()
    while len(targets)<48:
        # Even-length procedures are absent from the five-letter lesson corpus.
        program = "".join(rng.choices("udrhxAB",k=rng.choice([4,6,8])))
        v = simulate(program,n)
        twin = simulate(program,34-n)
        if len(set(v))>1 and len(set(twin))>1 and v not in targets and twin not in paired:
            paired.add(twin)
            targets[v] = "ordinary"
    # Adversary preserves all but one unannounced response, making five
    # queries insufficient for a general guarantee of identification.
    for i,base in enumerate(list(targets)[:24]):
        j = (7*i+2)%n
        perturbed = list(base)
        perturbed[j] = (base[j]+1)%n
        if tuple(perturbed) not in targets:
            targets[tuple(perturbed)] = "adversarial"
    return targets
