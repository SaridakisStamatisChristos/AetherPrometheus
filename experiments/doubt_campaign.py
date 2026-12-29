"""Run both panels. Each line contains a complete frozen population."""
import json
import sys
from collections import Counter
from multiprocessing import Pool
from random import Random
from doubt import COUNT, MODES, SIZE, cycle, evolve, replay, weather

BASES = (1210000, 1220000)
TEST = cycle()*8


def score(pop, trips, arm="normal"):
    totals = [0]*4
    # Identical genomes have identical trajectories on common weather.
    counts = Counter(tuple(map(tuple, brain)) for brain in pop)
    for brain, multiplicity in counts.items():
        for i, series in enumerate(zip(*replay(brain, trips, arm))):
            totals[i] += multiplicity*sum(series)
    return totals


def histories(seed, pop):
    # Same primary and secondary readings throughout each pair. Vary only
    # food placement during the prefix, keeping the final observation fixed.
    rng = Random(f"past/{seed}")
    totals = {}
    for lag in (0, 1, 4):
        for errors in (0, 1, 4):
            totals[f"{lag}/{errors}"] = [0, 0]
        for _ in range(64):
            prefix = weather(rng.getrandbits(64), [96]*(8+lag))
            order = rng.sample(range(8), 4)
            for errors in (0, 1, 4):
                past = [(c, s, c ^ (i in order[:errors]), b)
                        for i, (c, s, _, b) in enumerate(prefix)]
                probes = [past+[(c, s, 0, 0)] for c in range(2) for s in range(2)]
                for trips in probes:
                    for brain, n in pop:
                        buy, follow, _, _ = list(replay(brain, trips))[-1]
                        totals[f"{lag}/{errors}"][0] += n*buy
                        totals[f"{lag}/{errors}"][1] += n*follow
    return totals


def campaign(item):
    seed, mode = item
    pop = evolve(seed, mode)
    trips = weather(f"test/{seed}", TEST)
    scores = {arm: score(pop, trips, arm) for arm in ("normal", "reset", "sham", "deny")}
    for name, rates in [("abrupt", cycle(32, 0)*8), ("slow", cycle(48, 16)*4),
                        ("good", [96]*512), ("noise", [50]*512)]:
        scores[name] = score(pop, weather(f"test/{seed}", rates))
    for label, rate in [("high", 96), ("low", 50)]:
        sums = [0]*4
        for brain, n in Counter(tuple(map(tuple, g)) for g in pop).items():
            for value, row in zip(TEST, replay(brain, trips)):
                if value == rate:
                    for i, x in enumerate(row):
                        sums[i] += n*x
        scores[label] = sums
    counts = Counter(tuple(map(tuple, g)) for g in pop)
    return dict(seed=seed, mode=mode, pop=pop, scores=scores,
                histories=histories(seed, list(counts.items())))


if __name__ == "__main__":
    with Pool(4) as pool, open(sys.argv[1], "w") as log:
        for record in pool.imap(campaign, [(base+i, mode) for base in BASES
                                           for i in range(COUNT) for mode in MODES]):
            print(json.dumps(record, separators=(",", ":")), file=log, flush=True)
