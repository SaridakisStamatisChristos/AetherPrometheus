"""A source intervention followed by one choice at a separate wired device."""
from itertools import product
from random import Random
from gates import COST, downstream

BASES = (1410000, 1420000)
COUNT, SIZE, GENERATIONS = 24, 64, 160
MODES = ("variable", "fixed", "sham")
DEPTHS = (0, 1, 2, 3)
TRAIN = [(level, driver, path, driver ^ (sum(path) % 2))
         for level, driver in product(range(2), repeat=2)
         for depth in DEPTHS for path in product(range(2), repeat=depth)]


def founder(rng):
    # Source rows by initial level: operation, next state for low/high flow.
    source = [[rng.randrange(3), rng.randrange(4), rng.randrange(4)] for _ in range(2)]
    # Relay rows by state: final choice, next state for straight/crossed wire.
    return source + [[rng.randrange(2), rng.randrange(4), rng.randrange(4)] for _ in range(4)]


def mutate(g, rng, variable):
    child = [row.copy() for row in g]
    n = len(g)-2
    op = rng.randrange(10)
    if variable and op == 0:
        # Split an existing state and redirect a randomly chosen edge.
        i, j = rng.randrange(len(g)), rng.randrange(1, 3)
        child.append(g[2+g[i][j]].copy())
        child[i][j] = n
    elif variable and op == 1 and n > 1:
        dead = rng.randrange(n)
        child.pop(2+dead)
        for row in child:
            for j in (1, 2):
                if row[j] == dead:
                    row[j] = rng.randrange(n-1)
                elif row[j] > dead:
                    row[j] -= 1
    else:
        i, j = rng.randrange(len(g)), rng.randrange(3)
        child[i][j] = rng.randrange(n if j else (3 if i < 2 else 2))
    return child


def run(g, level, driver, path, arm="normal"):
    action, low, high = g[level]
    if arm == "deny":
        action = 0
    flow = downstream(level, driver, action)
    if arm == "invert" and action:
        flow ^= 1
    state = high if flow else low
    if arm == "reset":
        state = 0
    for wire in path:
        state = g[2+state][1+wire]
    return action, g[2+state][0]


def fitness(g, trials):
    total = 0
    for level, source, path, target in trials:
        action, choice = run(g, level, source, path)
        total += 10*(choice == target)-COST*(action != 0)
    return total


def evolve(seed, mode):
    rng = Random(f"relay/{seed}")
    pop = [founder(rng) for _ in range(SIZE)]
    for generation in range(GENERATIONS):
        trials = TRAIN
        if mode == "sham":
            coins = Random(f"sham/{seed}/{generation}")
            trials = [(x, coins.randrange(2), p, y) for x, _, p, y in TRAIN]
        scores = [fitness(g, trials) for g in pop]
        children = []
        for _ in pop:
            winner = max((rng.randrange(SIZE) for _ in range(3)), key=scores.__getitem__)
            parent = pop[winner]
            children.append(mutate(parent, rng, mode != "fixed") if rng.random() < .7 else parent)
        pop = children
    return pop
