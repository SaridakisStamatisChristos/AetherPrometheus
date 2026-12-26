"""Resource patches with heritable finite-state controllers and no behavior scores."""
from random import Random

CAPACITY = 48
PATCHES = 6
REGIMES = ("private", "shared", "private-fast", "shared-fast")


def founders(seed):
    rng = Random(f"birth/{seed}")
    agents = []
    for i in range(CAPACITY):
        # Four choices indexed by (memory, mark), eight transitions indexed
        # by (memory, mark, outcome). Each transition selects one of six
        # combinations of next memory and no write / write zero / write one.
        genome = [rng.randrange(2) for _ in range(4)] + [rng.randrange(6) for _ in range(8)]
        agents.append(dict(id=i, parent=-1, genome=genome, energy=27, memory=0,
                           patch=i % PATCHES, turns=0))
    return dict(next_id=CAPACITY, agents=agents)


def weather(seed, day, regime, agents):
    epoch = (day-1) // (1 if regime.endswith("-fast") else 8)
    rng = Random(f"rain/{seed}/{epoch}")
    if regime.startswith("shared"):
        bits = [rng.getrandbits(1) for _ in range(PATCHES)]
        return {a["id"]: bits[a["patch"]] for a in agents}
    # IDs persist across shuffles, births and deaths.
    return {a["id"]: Random(f"rain/{seed}/{epoch}/{a['id']}").getrandbits(1)
            for a in agents}


def forage(agent, rich, mark, *, erase=False, receipt=None):
    memory = 0 if erase else agent["memory"]
    index = 2 * memory + mark
    choice = agent["genome"][index]
    hit = int(choice == rich)
    outcome = hit if receipt is None else receipt
    transition = agent["genome"][4 + 2 * index + outcome]
    agent["memory"] = transition % 2
    agent["turns"] += 1
    return choice, hit, transition // 2 - 1


def offspring(agent, uid, rng):
    genes = agent["genome"].copy()
    if rng.random() < .35:
        i = rng.randrange(12)
        genes[i] = rng.randrange(2 if i < 4 else 6)
    patch = agent["patch"] if rng.random() < .95 else rng.randrange(PATCHES)
    energy = agent["energy"] // 2
    agent["energy"] -= energy
    return dict(id=uid, parent=agent["id"], genome=genes, energy=energy,
                memory=0, patch=patch, turns=0)


def advance(state, seed, day, regime, budget=CAPACITY):
    rng = Random(f"day/{seed}/{day}")
    agents = state["agents"]
    rng.shuffle(agents)
    resources = weather(seed, day, regime, agents)
    marks = [(0, None)] * PATCHES
    survivors, children, trace = [], [], []
    for i, a in enumerate(agents):
        a["energy"] -= 3
        if i < budget:
            p = a["patch"]
            bit, writer = marks[p]
            rich = resources[a["id"]]
            choice, hit, message = forage(a, rich, bit)
            a["energy"] += 9 * hit
            if message >= 0:
                marks[p] = message, a["id"]
            trace.append(dict(id=a["id"], patch=p, rich=rich, choice=choice, hit=hit,
                              writer=writer, mark=bit, sent=message, memory=a["memory"]))
        if a["energy"] <= 0:
            continue
        survivors.append(a)
        if a["energy"] >= 54:
            children.append(offspring(a, state["next_id"], rng))
            state["next_id"] += 1
    population = survivors + children
    rng.shuffle(population)
    state["agents"] = population[:CAPACITY]
    return dict(age=day, actions=trace, marks=marks, costs={"turns": len(trace)},
                population=len(state["agents"]), births=len(children),
                deaths=len(agents)+len(children)-len(state["agents"]))
