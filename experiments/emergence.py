"""Finite energy ecology. No scientific objectives or privileged roles."""
from random import Random

# Each instruction maps the accumulator and the environment to the next state.
OPS = ("flip", "zero", "one", "skip_if", "load", "store", "read", "mark",
       "small", "large", "stop")
WIDTH = 12
CAPACITY = 48


def founders(seed):
    rng = Random(f"origin/{seed}")
    return dict(next_id=CAPACITY, mark=0, writer=-1, agents=[
        dict(id=i, parent=-1, genome=[rng.randrange(len(OPS)) for _ in range(WIDTH)],
             energy=25, memory=0) for i in range(CAPACITY)])


def climate(seed, day, regime):
    interval = {"volatile": 1, "fixed": 10**12, "decoy": 1, "seasonal": 8}[regime]
    return Random(f"climate/{seed}/{(day-1)//interval}").getrandbits(1)


def act(agent, rich, mark, writer, noise, scrambled=False, mute=False, erase=False, isolate=False):
    """One bounded program execution. Traces are collected only for observers."""
    acc = pc = 0
    energy = -3
    memory = 0 if erase else agent["memory"]
    small = []
    large = None
    read = None
    while pc < WIDTH:
        op = OPS[agent["genome"][pc]]
        pc += 1
        if op == "flip":
            acc ^= 1
        elif op == "zero":
            acc = 0
        elif op == "one":
            acc = 1
        elif op == "skip_if":
            pc += acc
        elif op == "load":
            acc = memory
        elif op == "store":
            memory = acc
        elif op == "read":
            read = writer
            acc = 0 if mute or (isolate and writer != agent["id"]) else mark
        elif op == "mark":
            mark, writer = acc, agent["id"]
        elif op == "small":
            # A small draw costs three units and returns one unit if rich.
            success = int(acc == rich)
            energy += success - 3
            feedback = (noise >> pc) & 1 if scrambled else success
            small.append([acc, feedback])
            acc = feedback
        elif op == "large":
            # A large draw ends the day and pays twelve or zero.
            large = acc
            energy += 12 * int(acc == rich)
            break
        else:
            break
    return dict(delta=energy, memory=memory, mark=mark, writer=writer,
                small=small, large=large, read=read)


def mutate(genome, rng):
    child = genome.copy()
    for _ in range(1 + int(rng.random() < .15)):
        child[rng.randrange(WIDTH)] = rng.randrange(len(OPS))
    return child


def advance(state, seed, day, regime, budget=CAPACITY):
    """No births act until the next day. A full habitat has random displacement."""
    rng = Random(f"habitat/{seed}/{day}")
    rich = climate(seed, day, regime)
    agents = state["agents"]
    rng.shuffle(agents)
    trace = []
    survivors, children = [], []
    for i, agent in enumerate(agents):
        if i >= budget:
            agent["energy"] -= 3
        else:
            out = act(agent, rich, state["mark"], state["writer"], rng.getrandbits(16),
                      scrambled=regime == "decoy")
            agent["energy"] += out["delta"]
            agent["memory"] = out["memory"]
            state["mark"], state["writer"] = out["mark"], out["writer"]
            trace.append(dict(id=agent["id"], **out))
        if agent["energy"] <= 0:
            continue
        survivors.append(agent)
        if agent["energy"] >= 50:
            half = agent["energy"] // 2
            agent["energy"] -= half
            children.append(dict(id=state["next_id"], parent=agent["id"],
                                 genome=mutate(agent["genome"], rng), energy=half, memory=0))
            state["next_id"] += 1
    population = survivors + children
    rng.shuffle(population)
    state["agents"] = population[:CAPACITY]
    return dict(age=day, rich=rich, actions=trace, births=len(children),
                deaths=len(agents)+len(children)-len(state["agents"]),
                population=len(state["agents"]), costs={"turns": len(trace)})
