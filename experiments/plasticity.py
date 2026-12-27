"""Evolve decision, state transition and emission independently."""
from random import Random

POP = 32
GENERATIONS = 120
DAYS = 16
BLANK = 2
ARMS = ("seasonal", "bare", "neutral")
# Six (memory, input) decisions and twelve (memory, input, hit) entries
# apiece for state changes and emissions. A blank emission clears the mark.
LIMITS = [2]*18 + [3]*12


def founders(seed):
    rng = Random(f"genes/{seed}")
    return [[rng.randrange(n) for n in LIMITS] for _ in range(POP)]


def visit(genes, state, mark, food, receipt=None):
    slot = state*3 + mark
    hit = int(genes[slot] == food)
    index = slot*2 + (hit if receipt is None else receipt)
    return genes[6+index], genes[18+index], hit


def seasons(rng, bare):
    # Independent random weather, balanced polarities and fixed visit order
    # within each day for all competitors. Both siblings change roles.
    for polarity in (0, 1):
        days = []
        for _ in range(DAYS):
            food = rng.getrandbits(1)
            visible = rng.randrange(4) != 0
            mark = food ^ polarity if visible and not bare else BLANK
            days.append((food, mark, rng.getrandbits(1)))
        yield days


def harvest(genes, weather):
    total = 0
    for days in weather:
        state = [0, 0]
        for food, mark, first in days:
            second = 1-first
            state[first], sent, hit = visit(genes, state[first], mark, food)
            state[second], _, other = visit(genes, state[second], sent, food)
            total += hit + other
    return total


def evolve(seed, arm):
    if arm not in ARMS:
        raise ValueError(arm)
    population = founders(seed)
    rng = Random(f"births/{seed}")
    climate = Random(f"seasons/{seed}")
    for _ in range(GENERATIONS):
        weather = list(seasons(climate, arm == "bare"))
        scores = ([0]*POP if arm == "neutral" else
                  [harvest(g, weather) for g in population])
        children = []
        for _ in range(POP):
            candidates = [rng.randrange(POP) for _ in range(3)]
            winner = max(candidates, key=scores.__getitem__)
            genes = population[winner].copy()
            if rng.random() < .55:
                i = rng.randrange(len(genes))
                genes[i] = rng.randrange(LIMITS[i])
            children.append(genes)
        population = children
    return population
