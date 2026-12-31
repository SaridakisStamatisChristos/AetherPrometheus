"""Exact path counts and exhaustive equivalence checking of frozen controllers."""
import json
import sys
from collections import Counter, deque
from itertools import product
from multiprocessing import Pool
from gates import downstream
from relay import BASES, COUNT, MODES, evolve

DEPTHS = (0, 1, 2, 3, 4, 8, 32)
ARMS = ("normal", "deny", "invert", "reset", "independent")


def starts(g, arm):
    for x, driver in product(range(2), repeat=2):
        action, low, high = g[x]
        if arm == "deny":
            action = 0
        flow = downstream(x, driver, action)
        if arm == "invert" and action:
            flow ^= 1
        state = high if flow else low
        if arm == "reset":
            state = 0
        for target in range(2) if arm == "independent" else (driver,):
            yield x, driver, state, target


def witness(g):
    """Shortest failing input, or None if no reachable pair disagrees."""
    queue = deque((x, d, s, y, "") for x, d, s, y in starts(g, "normal"))
    seen = set()
    while queue:
        x, driver, state, target, path = queue.popleft()
        if (state, target) in seen:
            continue
        seen.add((state, target))
        if g[2+state][0] != target:
            return [x, driver, path]
        for wire in (0, 1):
            queue.append((x, driver, g[2+state][1+wire], target ^ wire, path+str(wire)))
    return None


def hits(g, arm):
    counts = Counter((s, y) for _, _, s, y in starts(g, arm))
    result = []
    for depth in range(max(DEPTHS)+1):
        if depth in DEPTHS:
            result.append(sum(n for (s, y), n in counts.items() if g[2+s][0] == y))
        nxt = Counter()
        for (s, y), n in counts.items():
            nxt[g[2+s][1], y] += n
            nxt[g[2+s][2], 1-y] += n
        counts = nxt
    return result


def campaign(item):
    seed, mode = item
    pop = evolve(seed, mode)
    counts = Counter(tuple(map(tuple, g)) for g in pop)
    scores = {}
    for arm in ARMS:
        totals = [0]*len(DEPTHS)
        for g, n in counts.items():
            for i, value in enumerate(hits(g, arm)):
                totals[i] += n*value
        scores[arm] = totals
    return dict(seed=seed, mode=mode, pop=pop, scores=scores,
                failures=[witness(g) for g in pop])


if __name__ == "__main__":
    jobs = [(b+i, m) for b in BASES for i in range(COUNT) for m in MODES]
    with Pool(4) as pool, open(sys.argv[1], "w") as log:
        for record in pool.imap(campaign, jobs):
            print(json.dumps(record, separators=(",", ":")), file=log, flush=True)
