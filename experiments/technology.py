"""Finite loose stones, two ledges and no writable site registers."""
from random import Random

from plasticity import POP

SITES = 12
DEPTH = 16
ROUNDS = 120
# For each of two siblings: side by relative height, then transfer by
# feedback and height of the chosen stack. No special construction opcode.
LIMITS = ([2]*3 + [7]*12)*2
# Indices 0 and 1 are chosen and opposite ledges, 2 is the ground.
MOVES = (None, (2, 0), (2, 1), (0, 2), (1, 2), (0, 1), (1, 0))


def landscape(key, depth=DEPTH):
    rng = Random(key)
    sites = [(rng.randrange(2), rng.randrange(1, 5)) for _ in range(SITES)]
    return sites, [rng.sample(range(SITES), 8) for _ in range(depth)]


def act(g, role, stones, site, blind=False, locked=False):
    left, right, _ = stones
    offset = role*15
    relative = 0 if blind else (left > right) - (left < right)
    side = g[offset+1+relative]
    food, height = site
    feedback = 2 if stones[side]+1 < height else int(side == food)
    count = 0 if blind else stones[side]
    transfer = MOVES[g[offset+3+4*feedback+count]]
    moved = 0
    if transfer and not locked:
        src, dst = (i if i == 2 else i ^ side for i in transfer)
        if stones[src]:
            stones[src] -= 1
            stones[dst] += 1
            moved = 1
    return int(feedback == 1), moved


def play(pop, world, arm="intact", rng=None):
    sites, schedule = world
    stacks = [[0, 0, 3] for _ in sites]
    rows = []
    for t, visits in enumerate(schedule):
        if arm == "reset" or (arm == "quake" and t == 8):
            stacks = [[0, 0, 3] for _ in sites]
        if arm == "shuffle":
            rng.shuffle(stacks)
        g = rng.choice(pop) if arm == "mixed" else pop[0]
        hits = moves = support = reused = 0
        for j, i in enumerate(visits):
            role = j % 2
            if arm in ("first", "second"):
                role = int(arm == "second")
            site = sites[i]
            hit, moved = act(g, role, stacks[i], site, arm == "blind",
                             arm == "locked" or (arm == "freeze" and t >= 8))
            hits += hit
            moves += moved
            # Each site is visited once at most in a generation.
            support += hit * (site[1] > 1)
            reused += hit * (site[1] >= 3)
        rows.append([hits, moves, support, reused])
    return rows


def net(rows):
    return sum(10*h-m for h, m, *_ in rows)


def evolve(seed, neutral=False):
    rng = Random(f"rocks/{seed}")
    pop = [[rng.randrange(n) for n in LIMITS] for _ in range(POP)]
    for generation in range(ROUNDS):
        world = landscape(f"stone-training/{seed}/{generation}", 10)
        scores = [0]*POP if neutral else [net(play([g], world)) for g in pop]
        new = []
        for _ in range(POP):
            candidates = [rng.randrange(POP) for _ in range(3)]
            g = pop[max(candidates, key=scores.__getitem__)].copy()
            if rng.random() < .6:
                i = rng.randrange(len(g))
                g[i] = rng.randrange(LIMITS[i])
            new.append(g)
        pop = new
    return pop
