"""Overlapping cohorts in a shared patch. No selection or inherited state."""
from random import Random

from lifetime import advance, founders, forage

SIZE = 12
DAYS = 24
GENERATIONS = 10
ARMS = ("contact", "quarter", "transpose", "break", "private", "untied", "delayed")


def sign(x):
    return (x > 0) - (x < 0)


def visit(weight, mark, rich, coins, tied=True, delayed=False):
    """Signed bits. A zero mark denotes no previous visitor."""
    choice = sign(weight) * mark or coins[0]
    hit = int(choice == rich)
    # Binary feedback identifies the harvested side, even on a miss.
    observed = choice if hit else -choice
    before = weight
    weight += mark * observed
    # Use the same association in reverse, or disable this link.
    emitted = (sign(before if delayed else weight) * observed if tied else 0) or coins[1]
    return weight, emitted, hit


def schedule(seed, count):
    """Draw all randomness independent of behavior for paired interventions."""
    rng = Random(seed)
    order = list(range(count))
    bit = lambda: 2 * rng.getrandbits(1) - 1
    for _ in range(DAYS):
        rng.shuffle(order)
        yield order.copy(), bit(), [(bit(), bit(), bit()) for _ in order]


def cohort(adults, seed, *, private=False, tied=True, delayed=False, cut=False):
    """Only incoming marks connect cohorts. Adults retire after this call."""
    old = list(adults)
    weights = old + [0] * SIZE
    hits = 0
    for order, shared, draws in schedule(seed, len(weights)):
        mark = 0
        for i in order:
            rich = draws[i][2] if private else shared
            weights[i], mark, hit = visit(weights[i], mark, rich, draws[i], tied, delayed)
            if i >= len(old):
                hits += hit
            elif cut:
                mark = 0
    return weights[len(old):], hits


def source(seed, origin):
    if origin == "blank":
        return cohort([], f"origin/{seed}")[0]
    if origin != "evolved":
        raise ValueError(origin)
    state = founders(seed)
    for day in range(1, 501):
        advance(state, seed, day, "shared-fast")
    # Sample donors without filtering for signaling ability.
    # These agents seed the first contact only, via their emitted bits.
    return Random(f"sample/{seed}").sample(state["agents"], SIZE)


def legacy_contact(adults, seed, private, tied, cut, delayed):
    """Run v11 donors alongside the first blank adoptees."""
    donors = [dict(a) for a in adults]
    young = [0] * SIZE
    hits = 0
    for order, shared, draws in schedule(seed, 2 * SIZE):
        mark = 0
        for i in order:
            rich = draws[i][2] if private else shared
            if i < SIZE:
                sent = forage(donors[i], int(rich > 0), int(mark > 0))[2]
                if sent >= 0:
                    mark = 2 * sent - 1
                if cut:
                    mark = 0
            else:
                j = i - SIZE
                young[j], mark, hit = visit(young[j], mark, rich, draws[i], tied, delayed)
                hits += hit
    return young, hits


def orientation(population):
    if isinstance(population[0], dict):
        def signal(a, side):
            return max(0, forage(dict(a), side, 0)[2])
        return sum(signal(a, 1) - signal(a, 0) for a in population)
    return sum(map(sign, population))


def relay(pair, seed, arm):
    """Two independent histories followed by identical schedules on both sides."""
    if arm not in ARMS:
        raise ValueError(arm)
    trace = []
    for g in range(1, GENERATIONS + 1):
        a, b = pair
        if g == 5:
            n = {"quarter": SIZE // 4, "transpose": SIZE}.get(arm, 0)
            pair = (b[:n] + a[n:], a[:n] + b[n:])
        step = legacy_contact if isinstance(pair[0][0], dict) else cohort
        results = [step(p, f"relay/{seed}/{g}", private=arm == "private",
                        tied=arm != "untied", delayed=arm == "delayed",
                        cut=arm == "break" and g == 5)
                   for p in pair]
        pair = [r[0] for r in results]
        trace.append(dict(weights=pair, hits=[r[1] for r in results]))
    return trace
