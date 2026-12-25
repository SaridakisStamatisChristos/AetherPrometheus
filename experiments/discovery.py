"""Exact inference from a bounded measurement interface. No generator access."""
from fractions import Fraction
from functools import lru_cache
from math import comb
from random import Random


def clean(p):
    return {k:v for k,v in p.items() if v}


def add(a,b,scale=1):
    p = a.copy()
    for k,v in b.items():
        p[k] = p.get(k,0)+scale*v
    return clean(p)


def multiply(a,b):
    p = {}
    for (i,j),v in a.items():
        for (u,w),z in b.items():
            key = i+u,j+w
            p[key] = p.get(key,0)+v*z
    return clean(p)


def value(p,x,y):
    return sum(v*x**i*y**j for (i,j),v in p.items())


def pack(p):
    return [[i,j,int(v)] for (i,j),v in sorted(p.items())]


def unpack(rows):
    return {(i,j):v for i,j,v in rows}


def formula(p):
    return ' + '.join(f'{v}x^{i}y^{j}' for (i,j),v in sorted(p.items())).replace('+ -','- ') or '0'


@lru_cache(None)
def basis(i,j):
    p = {(0,0):1}
    for degree,axis in [(i,(1,0)),(j,(0,1))]:
        for k in range(degree):
            q = Fraction(1,k+1)
            p = multiply(p,{axis:q,(0,0):-k*q})
    return p


def interpolate(read,degree):
    result = {}
    for d in range(degree+1):
        for i in range(d+1):
            j = d-i
            c = sum((-1)**(d-a-b)*comb(i,a)*comb(j,b)*read(a,b)
                    for a in range(i+1) for b in range(j+1))
            if c:
                result = add(result,basis(i,j),c)
    if any(v.denominator!=1 for v in result.values()):
        return None
    return {k:int(v) for k,v in result.items()}


def discover(sensor, references, seed, degree=4):
    """Fit low-degree residuals around previously published functions."""
    readings = {}
    budget = (degree+1)*(degree+2)//2+5
    def read(x,y):
        if (x,y) not in readings:
            if len(readings)>=budget:
                raise RuntimeError("measurement limit")
            readings[x,y] = sensor(x,y)
        return readings[x,y]
    rng = Random(seed)
    checks = rng.sample([(i,j) for i in range(-7,0) for j in range(-7,8)],5)
    for x,y in checks:
        read(x,y)
    def fits(p):
        return p is not None and all(value(p,x,y)==readings[x,y] for x,y in checks)
    low = interpolate(read,2)
    if fits(low):
        return low,"interpolation",readings
    anchors = list(references)
    if len(anchors)==2:
        a,b = anchors
        anchors.extend([add(a,b),add(a,b,-1),multiply(a,b)])
    for p in anchors:
        for i,j in [(0,0),(1,0),(0,1),(1,1)]:
            prior = {(u+i,v+j):w for (u,v),w in p.items()}
            # The residual projection is linear. Infer its scale at a
            # challenge point and check the remaining observations.
            projection = interpolate(lambda x,y:value(prior,x,y),2)
            high = add(prior,projection,-1)
            for x,y in checks:
                denom = value(high,x,y)
                if denom:
                    scale,rem = divmod(read(x,y)-value(low,x,y),denom)
                    if not rem and scale:
                        proposal = add(low,high,scale)
                        if fits(proposal):
                            return proposal,"transfer",readings
                    break
    proposal = interpolate(read,degree)
    if fits(proposal):
        return proposal,"interpolation",readings
    return None,"unresolved",readings
