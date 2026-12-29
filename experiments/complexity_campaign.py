"""Common founders across cost treatments. Record extinct worlds too."""
import argparse
from collections import Counter
import json
from statistics import mean

from continuous import advance
from morphology import ARMS, SENSES, founders


def census(agents):
    traits = []
    for a in agents:
        cells, modules = a["brain"]
        rules = [r for m in modules for r in m]
        traits.append([len(rules), len(modules), cells,
                       len({r[0] for r in rules if r[0] < SENSES}),
                       len({r[4] for r in rules if r[3] == 10 and r[4] != 2})])
    return [mean(t) for t in zip(*traits)] if traits else None


def run(seed, arm, duration):
    state = founders(seed)
    snapshots = {0: census(state["agents"])}
    meals = turns = cost = depth = births = peak = 0
    established, symbols = set(), set()
    for day in range(1, duration+1):
        tick = advance(state, seed, day, arm, audit=True)
        people = state["agents"]
        turns += tick["costs"]["turns"]
        cost += tick["costs"]["cognition"]
        meals += tick["meals"]
        births += tick["births"]
        depth = max(depth, tick["depth"])
        counts = Counter(a["clade"] for a in people)
        established.update(c for c, n in counts.items() if n >= 4 and c >= 16)
        for a in people:
            if "actions" in a and a["actions"][10] != 2:
                symbols.add(a["actions"][10])
        if day % 100 == 0 or day == duration:
            peak = max(peak, max((sum(map(len, a["brain"][1])) for a in people), default=0))
        if day % 1000 == 0 or day == duration or not people:
            snapshots[day] = census(people)
        if not people:
            break
    return dict(seed=seed, arm=arm, horizon=duration, days=day, population=len(people),
                depth=depth, meals=meals, turns=turns, births=births, cost=cost,
                established=len(established), lost=len(established-set(counts)),
                sampled_peak=peak, symbols=sorted(symbols), snapshots=snapshots)


def report(rows):
    for arm in ARMS:
        group = [r for r in rows if r["arm"] == arm]
        ends = [list(r["snapshots"].values())[-1] for r in group if r["population"]]
        print(arm, "n", len(group), "alive", len(ends), "terminal means",
              [round(mean(v), 4) for v in zip(*ends)],
              "meals/day", round(mean(r["meals"]/r["horizon"] for r in group), 4),
              "max depth", max(r["depth"] for r in group),
              "established/lost", sum(r["established"] for r in group), sum(r["lost"] for r in group))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--holdout", action="store_true")
    parser.add_argument("--log", type=argparse.FileType("w"))
    args = parser.parse_args()
    base = 1020000 if args.holdout else 1010000
    for duration, n in ((40000, 1), (1000, 12)):
        rows = []
        for seed in range(base, base+n):
            for arm in ARMS:
                row = run(seed, arm, duration)
                rows.append(row)
                if args.log:
                    print(json.dumps(row), file=args.log, flush=True)
        report(rows)
