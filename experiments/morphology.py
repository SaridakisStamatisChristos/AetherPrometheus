"""Variable-length controller. A module is an ordered list of conditional writes."""
from random import Random

ARMS = ("adaptive", "free", "fixed", "expensive")
# Gather, ship, consent, renew, report, sanction, move, irrigate,
# aptitude, stone transfer, signal (unbounded integer, 2 means silence).
LIMITS = (2, 3, 2, 2, 3, 2, 3, 2, 2, 7, None)
SENSES = 12


def rule(rng, cells):
    target = rng.randrange(len(LIMITS)+cells)
    bound = LIMITS[target] if target < len(LIMITS) else 4
    return [rng.randrange(SENSES+cells), rng.randrange(3), rng.randrange(4),
            target, rng.randrange(bound or 4)]


def initial(seed, uid):
    rng = Random(f"controller/{seed}/{uid}")
    return [1, [[rule(rng, 1) for _ in range(4)] for _ in range(3)]]


def inherit(parent, rng, fixed=False):
    cells, modules = parent
    modules = [m.copy() for m in modules]
    i = rng.randrange(len(modules))
    block = modules[i]
    j = rng.randrange(len(block))
    op = rng.randrange(12)
    if fixed or op < 5:
        r = block[j].copy()
        field = rng.randrange(5)
        fresh = rule(rng, cells)
        if field == 3:
            r[3:] = fresh[3:]
        elif field == 4:
            bound = LIMITS[r[3]] if r[3] < len(LIMITS) else 4
            r[4] = rng.randrange(bound) if bound else max(0, r[4]+rng.choice((-1, 1)))
        elif field == 2:
            r[2] = max(0, r[2]+rng.choice((-1, 1)))
        else:
            r[field] = fresh[field]
        block[j] = r
    elif op == 5:
        block.insert(j, rule(rng, cells))
    elif op == 6 and len(block) > 1:
        block.pop(j)
    elif op == 7:
        modules.insert(i, block.copy())
    elif op == 8 and len(modules) > 1:
        modules.pop(i)
    elif op == 9:
        cells += 1
    elif op == 10 and cells:
        cells -= 1
        modules = [[[s % (SENSES+cells), test, n, t, v]
                    if t < len(LIMITS)+cells else rule(rng, cells)
                    for s, test, n, t, v in m] for m in modules]
    else:
        rng.shuffle(modules)
    return [cells, modules]


def decide(a, patch, field, stones, signal, report, irrigation, regime):
    cells, modules = a["brain"]
    stock = a["goods"]
    sensors = [1, stock[0], stock[1], a["receipt"], signal, report,
               patch%2, a["last"], field[0], field[1], stones[0]-stones[1], irrigation]
    # Internal writes are immediately readable by subsequent modules.
    memory = a["cells"]
    actions = [None]+[0]*9+[2]
    work = cells + len(modules)
    for block in modules:
        work += len(block)
        for src, test, n, dst, value in block:
            x = sensors[src] if src < SENSES else memory[src-SENSES]
            if (x == n if test == 0 else x < n if test == 1 else x > n):
                work += 1
                if dst < len(actions):
                    actions[dst] = value
                else:
                    memory[dst-len(actions)] = value
    rate = 0 if regime == "free" else 4 if regime == "expensive" else 1
    cost, a["fraction"] = divmod(a["fraction"]+rate*work, 128)
    a["energy"] -= cost
    return actions, cost


def attach(a, brain):
    a.update(clade=a["id"], divergence=0, brain=brain, cells=[0]*brain[0], last=0, fraction=0)


def founders(seed):
    from continuous import founders as habitat
    world = habitat(seed)
    for a in world["agents"]:
        a["g"] = []
        attach(a, initial(seed, a["id"]))
    return world
