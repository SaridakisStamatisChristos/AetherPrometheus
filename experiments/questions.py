"""A growing archive of exact synthetic response experiments."""
from collections import Counter
from math import comb
from random import Random
from discovery import add, multiply, value, clean

X,Y = {(1,0):1},{(0,1):1}
START = [X,Y,add(X,Y),multiply(X,Y)]
MOVES = ("couple","drive","mix","cascade","displace","difference","interaction")


def translate(p,h,k):
    q = Counter()
    for (i,j),v in p.items():
        for a in range(i+1):
            for b in range(j+1):
                q[a,b] += comb(i,a)*comb(j,b)*h**(i-a)*k**(j-b)*v
    return clean(q)


def construct(move,a,b,h,k):
    drive = add({(2,0):h},{(0,2):k})
    if move=="couple": return add(multiply(a,b),drive)
    if move=="drive": return add(multiply(a,X if h>0 else Y),drive,k)
    if move=="mix": return add(add(a,b,h),drive)
    if move=="cascade": return add(multiply(a,multiply(X,Y)),drive)
    shifted = translate(a,h,k)
    if move=="displace": return shifted
    if move=="difference": return add(shifted,a,-1)
    return add(add(shifted,a),add(translate(a,h,0),translate(a,0,k)),-1)


def instrument(move,a,b,h,k):
    # Evaluate the physical operations directly, without expanding a target.
    def measure(x,y):
        f = lambda i,j: value(a,i,j)
        z = f(x,y)
        d = h*x*x+k*y*y
        if move=="couple": return z*value(b,x,y)+d
        if move=="drive": return z*(x if h>0 else y)+k*d
        if move=="mix": return z+h*value(b,x,y)+d
        if move=="cascade": return x*y*z+d
        if move=="displace": return f(x+h,y+k)
        if move=="difference": return f(x+h,y+k)-z
        return f(x+h,y+k)+z-f(x+h,y)-f(x,y+k)
    return measure


def degree(p):
    return max((i+j for i,j in p),default=0)


def shape(p):
    # Ignore all coefficients, offsets and axis relabeling.
    terms = sorted(k for k in p if sum(k))
    return min(tuple(terms),tuple(sorted((b,a) for a,b in terms)))


def propose(seed,age,archive,seen,performance,policy):
    rng = Random(f"{seed}/{age}")
    # Increasing computational envelope, no last generation or fixed degree.
    ceiling = 3+age.bit_length()
    best = None
    for _ in range(1 if policy=="random" else 12):
        left,right = [rng.choice(archive) for _ in range(2)]
        move = rng.choice(MOVES)
        h,k = rng.choices([-2,-1,1,2],k=2)
        p = construct(move,left[1],right[1],h,k)
        if degree(p)>ceiling or not shape(p):
            continue
        win,n,cost,unique = performance[move]
        rate = (win+1)/(n+2)
        score = (shape(p) not in seen, -abs(rate-.65)+1/(n+1)+rng.random()*.2,
                 degree(p))
        if policy=="economical":
            # Use only past discovery yield and expenditure, never the answer
            # from an attempted fit on this candidate.
            efficiency = 12*(unique+1)/(cost+20)
            score = (shape(p) not in seen, efficiency+0.4/(n+1)**0.5+rng.random()*.12, degree(p))
        if best is None or score>best[0]:
            best = score,(move,left,right,h,k,p)
    if best:
        return best[1]
    return "drive",archive[0],archive[1],1,1,construct("drive",X,Y,1,1)
