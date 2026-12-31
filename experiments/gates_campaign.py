"""Paired evolution, transfer and counterfactual response substitution."""
import json
import sys
from collections import Counter
from multiprocessing import Pool
from gates import BASES, COUNT, MODES, evolve, replay, river

HAZARDS = {"fixed": 0, "slow": 2, "fast": 25, "iid": 50}
ARMS = ("normal", "deny", "sham", "invert", "reset", *HAZARDS)
LENGTH = 512


def counterfactual(g, days):
    # Branch only at spontaneous interventions. Compare both possible flow
    # responses, holding the next level fixed, before the next harvest.
    state = probes = switches = correct = 0
    for (level, driver, _), (tomorrow, _, _) in zip(days, days[1:]):
        _, action, zero, one = g[2*state+level]
        flow = level ^ (action == driver+1)
        state = one if flow else zero
        if action:
            probes += 1
            alt = zero if flow else one
            actual = g[2*state+tomorrow][0]
            inverted = g[2*alt+tomorrow][0]
            switches += actual != inverted
            correct += (actual == driver) - (inverted == driver)
    return probes, switches, correct


def campaign(item):
    seed, mode = item
    pop = evolve(seed, mode)
    counts = Counter(tuple(map(tuple, brain)) for brain in pop)
    scores = {}
    for arm in ARMS:
        days = river(f"test/{seed}", LENGTH, HAZARDS.get(arm, 8))
        total = [0]*3
        for g, n in counts.items():
            for i, series in enumerate(zip(*replay(g, days, arm))):
                total[i] += n*sum(series)
        scores[arm] = total
    normal = river(f"test/{seed}", LENGTH)
    branches = [sum(n*x for n, x in zip(counts.values(), column))
                for column in zip(*(counterfactual(g, normal) for g in counts))]
    return dict(seed=seed, mode=mode, pop=pop, scores=scores, branches=branches)


if __name__ == "__main__":
    jobs = [(base+i, mode) for base in BASES for i in range(COUNT) for mode in MODES]
    with Pool(4) as pool, open(sys.argv[1], "w") as log:
        for record in pool.imap(campaign, jobs):
            print(json.dumps(record, separators=(",", ":")), file=log, flush=True)
