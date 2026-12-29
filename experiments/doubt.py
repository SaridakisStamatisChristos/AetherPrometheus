"""Evolution of optional sampling under unannounced changes in cue quality."""
from random import Random

SIZE, GENERATIONS, COUNT = 64, 120, 24
MODES = {"changing": 4, "reactive": 1, "stable": 4}
PRICE = 2


def cycle(plateau=24, ramp=8):
    slope = [96 - 46 * i // (ramp + 1) for i in range(1, ramp + 1)]
    return [96]*plateau + slope + [50]*plateau + slope[::-1]


def weather(key, rates):
    rng = Random(key)
    trips = []
    for rate in rates:
        target = rng.randrange(2)
        cue = target ^ (rng.randrange(100) >= rate)
        sample = target ^ (rng.randrange(100) >= 90)
        trips.append((cue, sample, target, rng.randrange(2)))
    return trips


# Each (state, cue) row holds a purchase bit, three possible actions
# (no sample, sample zero, sample one), then two transitions per action
# slot indexed by whether food arrived. No transition is prescribed.
def founder(rng, states):
    return [[rng.randrange(2) for _ in range(4)] +
            [rng.randrange(states) for _ in range(6)] for _ in range(states*2)]


def mutate(brain, rng):
    child = brain.copy()
    i = rng.randrange(len(brain))
    row = child[i] = child[i].copy()
    j = rng.randrange(10)
    row[j] = 1-row[j] if j < 4 else rng.randrange(len(brain)//2)
    return child


def fitness(brain, trips):
    state = energy = 0
    for cue, sample, target, _ in trips:
        row = brain[2*state+cue]
        buy = row[0]
        slot = sample+1 if buy else 0
        meal = row[1+slot] == target
        state = row[4+2*slot+meal]
        energy += 10*meal - PRICE*buy
    return energy


def evolve(seed, mode):
    rng = Random(f"agents/{seed}")
    pop = [founder(rng, MODES[mode]) for _ in range(SIZE)]
    rates = cycle()
    for generation in range(GENERATIONS):
        key = f"train/{seed}/{generation}"
        offset = Random(key+"/phase").randrange(len(rates))
        schedule = rates[offset:] + rates[:offset]
        trips = weather(key, [96]*len(rates) if mode == "stable" else schedule)
        scores = [fitness(g, trips) for g in pop]
        children = []
        for _ in pop:
            winner = max((rng.randrange(SIZE) for _ in range(3)), key=scores.__getitem__)
            parent = pop[winner]
            children.append(mutate(parent, rng) if rng.random() < .7 else parent)
        pop = children
    return pop


def replay(brain, trips, arm="normal"):
    """Frozen trajectory. Only paid samples are visible before commitment."""
    state = 0
    for cue, sample, target, coin in trips:
        row = brain[2*state+cue]
        buy = row[0] if arm != "deny" else 0
        observed = sample if buy else -1
        choice = row[2+observed]
        hit = int(choice == target)
        feedback = coin if arm == "sham" else hit
        state = 0 if arm == "reset" else row[6+2*observed+feedback]
        yield (buy, int(choice == cue), hit, 10*hit-PRICE*buy)
