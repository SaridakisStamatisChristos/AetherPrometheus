"""Common garden for testing whether evolved signaling conventions are local."""
import argparse
from collections import Counter
import json
from random import Random
from statistics import mean

from lifetime import advance, forage, founders


def traits(agent):
    # A blank mark is zero. Silence preserves it. A constant encoder or
    # decoder has orientation zero. Opposite orientations cancel a bit flip.
    signals = [max(0, forage(dict(agent, memory=0), rich, 0)[2]) for rich in (0, 1)]
    send = signals[1] - signals[0]
    receive = agent["genome"][1] - agent["genome"][0]
    return send, receive


def census(state):
    return [(a["id"], a["patch"], *traits(a)) for a in state["agents"]]


def score(receivers, senders, local=False, exclude_self=False):
    """Average over both resources, then eligible senders, then receivers.

    Use the same receivers in all treatments. IDs are local to a world.
    """
    rates = []
    for uid, patch, _, decode in receivers:
        if not any(i != uid and p == patch for i, p, *_ in receivers):
            continue
        choices = [encode for i, p, encode, _ in senders
                   if (not local or (p == patch and i != uid)) and (not exclude_self or i != uid)]
        if choices:
            rates.append((1 + decode * sum(choices) / len(choices)) / 2)
    if not rates:
        raise ValueError("no eligible encounters")
    return mean(rates)


def grow(seed, regime):
    state = founders(seed)
    origin = census(state)
    for day in range(1, 501):
        advance(state, seed, day, regime)
        if day == 400:
            earlier = census(state)
    return dict(seed=seed, regime=regime, origin=origin, earlier=earlier, final=census(state))


def compare(worlds):
    # Each foreign world contributes equal weight, regardless of occupancy.
    output = []
    for i, w in enumerate(worlds):
        here = w["final"]
        own = score(here, here, local=True)
        foreign = mean(score(here, other["final"]) for j, other in enumerate(worlds) if i != j)
        earlier = [a for a in w["earlier"] if a[0] not in {b[0] for b in here}]
        output.append(dict(seed=w["seed"], founder=score(w["origin"], w["origin"], True),
                           local=own, mixed=score(here, here, exclude_self=True), foreign=foreign, flipped=1-own,
                           past=score(here, earlier), silent=.5,
                           orientation=dict(Counter(a[2] for a in here))))
    return output


def alignment(worlds, repeats=9999):
    # A world-level permutation null for coadaptation across the two roles.
    # Average the full sender pool, including self, only for this statistic.
    send = [mean(a[2] for a in w["final"]) for w in worlds]
    receive = [mean(a[3] for a in w["final"]) for w in worlds]
    def agreement():
        return sum(x*y for x, y in zip(send, receive))
    observed = agreement()
    rng = Random(711)
    hits = 0
    for _ in range(repeats):
        rng.shuffle(send)
        hits += agreement() >= observed - 1e-10
    return (hits + 1)/(repeats + 1)


def run(start, log=None, count=16):
    for regime in ("shared-fast", "private-fast"):
        worlds = [grow(seed, regime) for seed in range(start, start + count)]
        rows = compare(worlds)
        for w, row in zip(worlds, rows, strict=True):
            if log:
                print(json.dumps(dict(**w, scores=row)), file=log)
        metrics = {k: round(mean(row[k] for row in rows), 5)
                   for k in ("founder", "local", "mixed", "foreign", "past", "flipped")}
        print(regime, metrics, "local wins", sum(r["local"] > r["foreign"] for r in rows),
              "alignment p", alignment(worlds), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--holdout", action="store_true")
    parser.add_argument("--expanded", action="store_true")
    parser.add_argument("--log", type=argparse.FileType("w"))
    args = parser.parse_args()
    if args.expanded:
        run(180000 if args.holdout else 170000, args.log, 64)
    else:
        run(160000 if args.holdout else 150000, args.log)
