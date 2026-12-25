"""Private simulator. No code or constants imported by the learner."""
from random import Random
from itertools import product


class Universe:
    def __init__(self,seed,index):
        rng = Random(f"unknown/{seed}/{index}")
        self.family = ("transport","competition","composition","rare","inhomogeneous")[index%5]
        self.axes = rng.sample(range(-3,4), 4 if self.family=="rare" else 3)
        self.order = rng.sample(range(3),3)
        self.tables = [[rng.randrange(3) for _ in range(9)] for _ in range(2)]
        self.trigger = tuple(rng.randrange(3) for _ in range(4))

    def local(self,key):
        x,y,z = key[:3]
        if self.family=="transport":
            return y if x==self.order[0] else z
        if self.family=="competition":
            return max(key,key=self.order.index)
        if self.family=="rare":
            return (x+1)%3 if key==self.trigger else x
        a,b = self.tables
        return b[3*a[3*x+y]+z]

    def step(self,row):
        out = []
        for i in range(len(row)):
            y = self.local(tuple(row[(i+j)%len(row)] for j in self.axes))
            if self.family=="inhomogeneous" and i==0:
                y=(y+1)%3
            out.append(y)
        return out

    def audit(self,model):
        if model["status"]!="proposed":
            return None
        offsets = model["offsets"]
        # Compare functions on the union of their dependencies, including a
        # defect site. This covers all contexts on every ring of size >= 17.
        axes = sorted(set(offsets).union(self.axes))
        for values in product(range(3),repeat=len(axes)):
            cell = dict(zip(axes,values))
            actual = self.local(tuple(cell[d] for d in self.axes))
            if self.family=="inhomogeneous" or actual!=predict(model,cell.__getitem__):
                return False
        return True


def predict(model,get):
    i=0
    for d in model["offsets"]:
        i=3*i+get(d)
    return model["outputs"][i]


def rollout(world,model,seed):
    if model["status"]!="proposed":
        return False
    rng=Random(seed)
    actual=[rng.randrange(3) for _ in range(41)]
    predicted=actual.copy()
    for _ in range(64):
        actual=world.step(actual)
        predicted=[predict(model,lambda d:predicted[(i+d)%41]) for i in range(41)]
        if predicted!=actual:
            return False
    return True
