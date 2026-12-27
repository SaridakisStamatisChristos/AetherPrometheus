"""One generation per forager. A perishable public mark at each site."""
from random import Random

from plasticity import BLANK, POP

SITES = 32
VISITS = 6
DEPTH = 16
ROUNDS = 100
# choice by mark, reissue by mark, replacement by mark and outcome
LIMITS = [2]*3 + [3]*9


def terrain(seed, depth=DEPTH):
    rng = Random(seed)
    food = [rng.getrandbits(1) for _ in range(SITES)]
    return food, [rng.sample(range(SITES), VISITS) for _ in range(depth)]


def lifetime(g, marks, food, visits):
    fresh = [g[3+m] for m in marks]
    harvest = 0
    for i in visits:
        mark = marks[i]
        success = int(g[mark] == food[i])
        harvest += success
        fresh[i] = g[6 + 2*mark + success]
    return fresh, harvest


def yield_total(g, world):
    food, schedule = world
    marks = [BLANK]*SITES
    total = 0
    for visits in schedule:
        marks, harvest = lifetime(g, marks, food, visits)
        total += harvest
    return total


def evolve(seed, neutral=False):
    rng = Random(f"map-genes/{seed}")
    pop = [[rng.randrange(n) for n in LIMITS] for _ in range(POP)]
    for generation in range(ROUNDS):
        world = terrain(f"training/{seed}/{generation}", 8)
        scores = [0]*POP if neutral else [yield_total(g, world) for g in pop]
        children = []
        for _ in range(POP):
            candidates = [rng.randrange(POP) for _ in range(3)]
            g = pop[max(candidates, key=scores.__getitem__)].copy()
            if rng.random() < .4:
                i = rng.randrange(len(g))
                g[i] = rng.randrange(LIMITS[i])
            children.append(g)
        pop = children
    return pop
