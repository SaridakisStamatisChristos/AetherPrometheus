"""Two settlements, costly unilateral deliveries and persistent stocks."""
from random import Random

POP = 24
ROUNDS = 80
# Compare local and remote inventories. Did anything arrive yesterday?
# Six harvesting choices and six dispatch choices, independently mutable.
LIMITS = [2]*6 + [3]*6
MODES = ("joint", "pooled", "individual", "closed", "neutral")


def climate(key, days):
    rng = Random(key)
    return [(rng.randrange(5) != 0, rng.randrange(5) != 0) for _ in range(days)]


def slot(stock, home, received):
    a, b = stock[home], stock[1-home]
    return 3*received + 1 + (a > b) - (a < b)


def season(pair, weather, arm="open", log=None):
    stock = [[0, 0], [0, 0]]
    arrived = [0, 0]
    meals = [0, 0]
    sent = [0, 0]
    local = [0, 0]
    opposite = 0
    toll = 5 if arm == "expensive" else 1
    for rain in weather:
        if arm == "perish":
            stock = [[0, 0], [0, 0]]
        parcels = [-1, -1]
        for i, g in enumerate(pair):
            s = stock[i]
            memory = 0 if arm == "forget" else arrived[i]
            resource = i ^ g[slot(s, i, memory)]
            local[i] += resource == i
            s[resource] += 1 + int(resource == i and rain[i] and arm != "flat")
            action = g[6 + slot(s, i, memory)]
            if action and arm != "closed" and arm != f"block{i}":
                good = i ^ (action-1)
                if s[good]:
                    s[good] -= 1
                    parcels[i] = good
                    sent[i] += 1
        opposite += set(parcels) == {0, 1}
        for i in range(2):
            incoming = parcels[1-i]
            arrived[i] = int(incoming >= 0)
            if arrived[i]:
                stock[i][incoming] += 1
            if min(stock[i]):
                meals[i] += 1
                stock[i][0] -= 1
                stock[i][1] -= 1
        if log is not None:
            log.append((parcels, [s.copy() for s in stock]))
    energy = [10*m-toll*n for m, n in zip(meals, sent)]
    return dict(energy=energy, meals=meals, sent=sent, local=local,
                opposite=opposite, stock=stock)


def evolve(seed, mode):
    if mode not in MODES:
        raise ValueError(mode)
    rng = Random(f"valley/{seed}")
    pop = [[[rng.randrange(n) for n in LIMITS] for _ in range(2)] for _ in range(POP)]
    for generation in range(ROUNDS):
        days = climate(f"rain/{seed}/{generation}", 16)
        scores = []
        for pair in pop:
            if mode == "neutral":
                scores.append([0, 0])
                continue
            e = season(pair, days, "closed" if mode == "closed" else "open")["energy"]
            scores.append(e if mode == "individual" else [sum(e)]*2)
        new = []
        for _ in range(POP):
            draws = [[rng.randrange(POP) for _ in range(3)] for _ in range(2)]
            child = []
            for side in range(2):
                pool = draws[side] if mode in ("individual", "pooled") else draws[0]
                parent = max(pool, key=lambda j: scores[j][side])
                g = pop[parent][side].copy()
                if rng.random() < .35:
                    i = rng.randrange(len(g))
                    g[i] = rng.randrange(LIMITS[i])
                child.append(g)
            new.append(child)
        pop = new
    return pop
