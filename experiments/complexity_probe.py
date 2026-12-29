"""Exploratory paired forks, separate from the main cost comparison."""
from copy import deepcopy
from statistics import mean

from continuous import advance
from morphology import founders


def fork(world, seed, intervention):
    state = deepcopy(world)
    meals = 0
    for day in range(1001, 1033):
        if not state["agents"]:
            break
        for a in state["agents"]:
            if intervention == "erase":
                a["cells"] = [0]*len(a["cells"])
            elif intervention == "reverse" and day == 1001:
                # Reverse execution order while preserving rule and cell counts.
                a["brain"] = [a["brain"][0], list(reversed(a["brain"][1]))]
        meals += advance(state, seed, day, "adaptive", audit=True)["meals"]
    return meals


def probe(base):
    results = []
    for seed in range(base, base+12):
        world = founders(seed)
        for day in range(1, 1001):
            if not world["agents"]:
                break
            advance(world, seed, day, "adaptive", audit=True)
        results.append([fork(world, seed, arm) for arm in ("intact", "erase", "reverse")])
    print(base, "intact, erased, reversed", list(map(mean, zip(*results))))
    for i in (1, 2):
        print("intact wins/losses", sum(r[0] > r[i] for r in results),
              sum(r[0] < r[i] for r in results))


if __name__ == "__main__":
    for start in (1010000, 1020000):
        probe(start)
