"""Run frozen controllers on familiar and withheld wiring, plus paired reversals."""
import json
import sys
from collections import Counter
from multiprocessing import Pool
from random import Random
from calibration import COST, jobs, price, NOVEL, TRAIN, evolve, opposite, step, world

ARMS = ("normal", "deny", "sham", "invert", "reset", "novel", "long", "novel_long")
DAYS = 512


def tests(seed, arm):
    lengths = (5,) if arm.endswith("long") else (1, 1, 1, 2, 3)
    codes = NOVEL if arm.startswith("novel") else TRAIN
    return world(f"test/{seed}", codes, lengths, blocks=DAYS//16)


def evaluate(g, days, arm, split=False, fee=COST):
    state = buys = meals = 0
    for code, path, goal, coin in days:
        action, pick, state = step(g, 0 if arm == "reset" else state, code, path, coin, arm, split)
        buys += action != 0
        meals += pick == goal
    return buys, meals, 10*meals-fee*buys


def switches(seed):
    rng = Random(f"switch/{seed}")
    for code in TRAIN:
        for _ in range(8):
            yield code, [(rng.randrange(4),) for _ in range(32)]


def reversal(g, cases, split=False):
    # Common prefix, then change the wiring without a visible boundary.
    # At transfer use all 4 single-symbol routes from the same frozen state.
    totals = [0]*10
    for code, paths in cases:
        state = 0
        for path in paths[:16]:
            state = step(g, state, code, path, 0, split=split)[2]
        changed = opposite(code)
        for i, symbol_code in enumerate((code, changed)):
            for x in range(4):
                totals[i] += step(g, state, symbol_code, (x,), 0, "deny", split)[1] == symbol_code[x]
        for j, path in enumerate(paths[16:]):
            action, choice, state = step(g, state, changed, path, 0, split=split)
            bucket = 0 if j == 0 else 1 if j < 4 else 2 if j < 8 else 3
            totals[2+bucket] += choice == changed[path[0]]
            totals[6+bucket] += action != 0
    return totals


def campaign(item):
    seed, mode = item
    pop = evolve(seed, mode)
    counts = Counter(tuple(map(tuple, g)) for g in pop)
    split = mode.startswith("split")
    scores = {}
    for arm in ARMS:
        days = tests(seed, arm)
        totals = [0]*3
        for g, n in counts.items():
            for i, x in enumerate(evaluate(g, days, arm, split, price(mode))):
                totals[i] += n*x
        scores[arm] = totals
    cases = list(switches(seed))
    transfer = [0]*10
    for g, n in counts.items():
        for i, x in enumerate(reversal(g, cases, split)):
            transfer[i] += n*x
    return dict(seed=seed, mode=mode, pop=pop, scores=scores, transfer=transfer)


if __name__ == "__main__":
    tasks = jobs()
    with Pool(4) as pool, open(sys.argv[1], "w") as log:
        for record in pool.imap(campaign, tasks):
            print(json.dumps(record, separators=(",", ":")), file=log, flush=True)
