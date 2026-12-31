"""Hidden two-port wiring. Only a paid pulse reveals the effect of one symbol."""
from random import Random

BASES = (1510000, 1520000)
COUNT, SIZE, GENERATIONS = 24, 64, 180
A, B, C = ((0, 0, 1, 1), (0, 1, 0, 1), (0, 1, 1, 0))


def opposite(code):
    return tuple(1-x for x in code)


TRAIN = (A, opposite(A), B, opposite(B))
NOVEL = (C, opposite(C))
MODES = ("variable", "fixed", "sham", "all")
FOLLOWUP = (1530000, 1540000)
PAIRED = ("joint", "split", "split_sham")
CHEAP = (1550000, 1560000)
LOW_PRICE = ("split_low", "split_low_sham")
COST = 2


def price(mode):
    return 0.25 if mode in LOW_PRICE else COST


def jobs():
    return [(b+i, m) for bases, modes in ((BASES, MODES), (FOLLOWUP, PAIRED), (CHEAP, LOW_PRICE), (CHEAP, ("split", "split_sham")))
            for b in bases for i in range(COUNT) for m in modes]



def world(key, codes, lengths=(1, 1, 1, 2, 3), blocks=4, span=16):
    rng = Random(key)
    days = []
    for _ in range(blocks):
        code = rng.choice(codes)
        for _ in range(span):
            path = tuple(rng.randrange(4) for _ in range(rng.choice(lengths)))
            days.append((code, path, sum(code[x] for x in path) % 2, rng.randrange(2)))
    return days


def founder(rng):
    # Operation 0 skips, 1..4 pulse one symbol. Edges for silence, low,
    # high, four symbols, then the end-of-route transition. Last bit is outlet.
    return [[rng.randrange(5), *(rng.randrange(4) for _ in range(8)), rng.randrange(2)]
            for _ in range(4)]


def mutate(g, rng, variable):
    child = [row.copy() for row in g]
    n = len(g)
    i = rng.randrange(n)
    op = rng.randrange(12)
    if variable and op == 0:
        edge = rng.randrange(1, 9)
        child.append(g[g[i][edge]].copy())
        child[i][edge] = n
    elif variable and op == 1 and n > 1:
        child.pop(i)
        for row in child:
            for j in range(1, 9):
                if row[j] == i:
                    row[j] = rng.randrange(n-1)
                elif row[j] > i:
                    row[j] -= 1
    else:
        j = rng.randrange(10)
        child[i][j] = rng.randrange(5 if j == 0 else 2 if j == 9 else n)
    return child


def step(g, state, code, path, coin, arm="normal", split=False):
    row = g[state]
    action = 0 if arm == "deny" else row[0]
    edge = 1
    if action:
        value = coin if arm == "sham" else code[action-1]
        edge = 2+(value ^ (arm == "invert"))
    memory = state = row[edge]
    for symbol in path:
        state = g[state][4+symbol]
    return action, g[state][9], memory if split else g[state][8]


def fitness(g, days, arm, split=False, fee=COST):
    state = energy = 0
    for code, path, goal, coin in days:
        action, pick, state = step(g, state, code, path, coin, arm, split)
        energy += 10*(pick == goal)-fee*(action != 0)
    return energy


def evolve(seed, mode):
    rng = Random(f"calibration/{seed}")
    pop = [founder(rng) for _ in range(SIZE)]
    codes = TRAIN+NOVEL if mode == "all" else TRAIN
    arm = "sham" if mode.endswith("sham") else "normal"
    for generation in range(GENERATIONS):
        days = world(f"train/{seed}/{generation}", codes)
        if mode in PAIRED + LOW_PRICE:
            # Each legend occurs exactly once in a random order. All four
            # blocks share the same paths to balance opposite destinations.
            order = list(TRAIN)
            Random(f"order/{seed}/{generation}").shuffle(order)
            days = [(code, p, sum(code[x] for x in p) % 2, days[16*i+j][3])
                    for i, code in enumerate(order)
                    for j, (_, p, _, _) in enumerate(days[:16])]
        scores = [fitness(g, days, arm, mode.startswith("split"), price(mode)) for g in pop]
        children = []
        for _ in pop:
            best = max((rng.randrange(SIZE) for _ in range(3)), key=scores.__getitem__)
            parent = pop[best]
            children.append(mutate(parent, rng, mode != "fixed") if rng.random() < .7 else parent)
        pop = children
    return pop
