"""Two observationally identical mechanisms, distinguishable by intervention."""
from random import Random

STATES, SIZE, GENERATIONS = 4, 64, 120
BASES, COUNT = (1310000, 1320000), 24
MODES = ("active", "sham", "reactive")
COST = 2


def river(key, length, hazard=8):
    rng = Random(key)
    driver = rng.randrange(2)
    days = []
    for _ in range(length):
        driver ^= rng.randrange(100) < hazard
        days.append((rng.randrange(2), driver, rng.randrange(2)))
    return days


def downstream(level, driver, action):
    gates = (level ^ (action == 1), level ^ (action == 2))
    return gates[driver]


def founder(rng, states):
    # For each (state, level), choose harvest, intervention and two successors.
    return [[rng.randrange(2), rng.randrange(3), rng.randrange(states), rng.randrange(states)]
            for _ in range(states*2)]


def mutate(g, rng):
    child = g.copy()
    i = rng.randrange(len(g))
    row = child[i] = g[i].copy()
    j = rng.randrange(4)
    row[j] = rng.randrange((2, 3, len(g)//2, len(g)//2)[j])
    return child


def fitness(g, days, sham):
    state = energy = 0
    for level, driver, coin in days:
        choice, action, zero, one = g[2*state+level]
        energy += 10*(choice == driver) - COST*(action != 0)
        flow = downstream(level, coin if sham else driver, action)
        state = one if flow else zero
    return energy


def evolve(seed, mode):
    rng = Random(f"gates/{seed}")
    states = 1 if mode == "reactive" else STATES
    pop = [founder(rng, states) for _ in range(SIZE)]
    for generation in range(GENERATIONS):
        days = river(f"train/{seed}/{generation}", 64)
        scores = [fitness(g, days, mode == "sham") for g in pop]
        children = []
        for _ in pop:
            best = max((rng.randrange(SIZE) for _ in range(3)), key=scores.__getitem__)
            parent = pop[best]
            children.append(mutate(parent, rng) if rng.random() < .7 else parent)
        pop = children
    return pop


def replay(g, days, arm="normal"):
    state = 0
    for level, driver, coin in days:
        row = g[2*state+level]
        choice = row[0]
        action = 0 if arm == "deny" else row[1]
        hit = int(choice == driver)
        paid = int(action != 0)
        response = downstream(level, coin if arm == "sham" else driver, action)
        if arm == "invert" and paid:
            response ^= 1
        state = 0 if arm == "reset" else row[2+response]
        yield paid, hit, 10*hit-COST*paid


def periodic(days, interval):
    """Probe from day one at fixed intervals. Carry the last inferred driver."""
    estimate = energy = 0
    for t, (level, driver, _) in enumerate(days):
        energy += 10*(estimate == driver)
        if interval and t % interval == 0:
            energy -= COST
            estimate = int(downstream(level, driver, 1) == level)
    return energy
