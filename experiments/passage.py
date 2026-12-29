"""Partial observation and delayed harvest with v20-style conditional writes."""
from random import Random

POP = 20
ROUNDS = 100
TRIPS = 12
MODES = ("persistent", "reactive")
# Constant, local cue (2 means absent), physical location, private cells.
INPUTS = 3


def rule(rng, cells, copy=False):
    return [rng.randrange(INPUTS+cells), rng.randrange(3), rng.randrange(3),
            rng.randrange(1+cells), rng.randrange(2+INPUTS+cells if copy else 2)]


def initial(rng, copy=False):
    return [1, [rule(rng, 1, copy) for _ in range(6)]]


def mutate(brain, rng, copy=False):
    cells, rules = brain
    rules = rules.copy()
    i = rng.randrange(len(rules))
    op = rng.randrange(10)
    if op < 5:
        r = rules[i].copy()
        k = rng.randrange(5)
        r[k] = rule(rng, cells, copy)[k]
        rules[i] = r
    elif op == 5:
        rules.insert(i, rule(rng, cells, copy))
    elif op == 6 and len(rules) > 1:
        rules.pop(i)
    elif op == 7:
        cells += 1
    elif op == 8 and cells:
        cells -= 1
        rules = [r if r[0] < INPUTS+cells and r[3] <= cells and r[4] < 2+INPUTS+cells else rule(rng, cells, copy)
                 for r in rules]
    else:
        rng.shuffle(rules)
    return [cells, rules]


def weather(key, count, delay=2, error=.15, bias=.5):
    rng = Random(key)
    trips = []
    for _ in range(count):
        rich = int(rng.random() < bias)
        cue = rich ^ int(rng.random() < error)
        trips.append((cue, delay, rng.getrandbits(1), rich))
    return trips


def step(rules, memory, location, cue, fallback):
    sensors = (1, cue, location)
    action = fallback
    work = len(memory) + len(rules)
    for src, test, n, dst, v in rules:
        x = sensors[src] if src < INPUTS else memory[src-INPUTS]
        if (x == n if test == 0 else x < n if test == 1 else x > n):
            work += 1
            if v >= 2:
                ref = v-2
                v = (sensors[ref] if ref < INPUTS else memory[ref-INPUTS]) % 2
            if dst:
                memory[dst-1] = v
            else:
                action = v
    return action, work


def passage(brain, memory, cue, delay, fallback, erase=False):
    """No resource identity or previous harvest is available to this function."""
    cells, rules = brain
    work = 0
    for t in range(delay+2):
        if erase:
            memory[:] = [0]*cells
        location = 0 if t == 0 else 2 if t > delay else 1
        choice, cost = step(rules, memory, location, cue if t == 0 else 2, fallback)
        work += cost
    return choice, work


def lifetime(brain, trips, erase=False):
    memory = [0]*brain[0]
    hits = work = 0
    choices = []
    for cue, delay, fallback, target in trips:
        choice, cost = passage(brain, memory, cue, delay, fallback, erase)
        # Committed route. Meal arrives one tick later with no intervening action.
        choices.append(choice)
        hits += choice == target
        work += cost
    return hits, work, choices


def evolve(seed, mode, copy=False, size=POP):
    if mode not in MODES:
        raise ValueError(mode)
    rng = Random(f"brains/{seed}")
    pop = [initial(rng, copy) for _ in range(size)]
    for generation in range(ROUNDS):
        trips = weather(f"rain/{seed}/{generation}", TRIPS)
        scores = []
        for g in pop:
            hits, work, _ = lifetime(g, trips, mode == "reactive")
            scores.append(1280*hits-work)
        children = []
        for _ in range(size):
            candidates = [rng.randrange(size) for _ in range(3)]
            parent = pop[max(candidates, key=scores.__getitem__)]
            children.append(mutate(parent, rng, copy) if rng.random() < .6 else parent)
        pop = children
    return pop
