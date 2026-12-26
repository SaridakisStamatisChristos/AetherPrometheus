"""Common-garden assays. The same genomes experience each intervention."""
import argparse
from collections import Counter
import json
from random import Random

from lifetime import PATCHES, REGIMES, advance, forage, founders, weather


def assay(state, seed, regime, intervention="intact", days=96):
    agents = [dict(a, memory=0, turns=0) for a in state["agents"]]
    hits = Counter()
    for day in range(1, days + 1):
        Random(f"order/{seed}/{day}").shuffle(agents)
        noise = Random(f"noise/{seed}/{day}")
        rich = weather(f"test/{seed}", day, regime, agents)
        marks = [0] * PATCHES
        for a in agents:
            patch = a["patch"]
            bit = marks[patch]
            fake = noise.getrandbits(1)
            _, hit, message = forage(a, rich[a["id"]], bit,
                erase=intervention == "erase",
                receipt=fake if intervention == "receipt" else None)
            if message >= 0 and intervention != "mute":
                marks[patch] = fake if intervention == "scramble" else message
            hits[(day-1) % 8] += hit
    return [hits[i] / max(1, len(agents)*(days//8)) for i in range(8)]


def reversal(agent):
    # Same genome, no neighbors, both possible starting resources, one reversal.
    for initial in (0, 1):
        a = dict(agent, memory=0)
        outcomes = [forage(a, rich, 0)[1] for rich in [initial]*4 + [1-initial]*4]
        if outcomes[1:4] != [1]*3 or outcomes[4:] != [0, 1, 1, 1]:
            return False
    return True


def relay(sender, receiver):
    # Start with blank state. Vary only the sender's resource. Silence leaves zero.
    for rich in (0, 1):
        message = forage(dict(sender, memory=0), rich, 0)[2]
        index = max(0, message)
        if receiver["genome"][index] != rich:
            return False
    return True


def phenotypes(state):
    agents = state["agents"]
    pairs = [(a, b) for a in agents for b in agents if a is not b and a["patch"] == b["patch"]]
    return dict(reversal=sum(map(reversal, agents)), population=len(agents),
                relay=sum(relay(a, b) for a, b in pairs), pairs=len(pairs))


def run(seed, regime, days=500):
    state = founders(seed)
    before = phenotypes(state)
    initial = assay(state, seed, regime)
    for day in range(1, days+1):
        advance(state, seed, day, regime)
    tests = {mode: assay(state, seed, regime, mode)
             for mode in ("intact", "erase", "receipt", "mute", "scramble")}
    return dict(seed=seed, regime=regime, days=days, initial=initial, before=before,
                final=phenotypes(state), tests=tests, state=state)


def report(rows):
    for regime in REGIMES:
        group = [r for r in rows if r["regime"] == regime]
        def mean(values):
            return round(sum(values) / len(group), 5)
        scores = {m: mean(sum(r["tests"][m])/8 for r in group) for m in group[0]["tests"]}
        scores["first"] = mean(r["tests"]["intact"][0] for r in group)
        scores["late"] = mean(sum(r["tests"]["intact"][1:])/7 for r in group)
        scores["initial"] = mean(sum(r["initial"])/8 for r in group)
        for tag in ("before", "final"):
            scores[tag] = dict(sum((Counter(r[tag]) for r in group), Counter()))
        print(regime, scores, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--holdout", action="store_true")
    parser.add_argument("--log", type=argparse.FileType("w"))
    args = parser.parse_args()
    start = 140000 if args.holdout else 130000
    rows = []
    for regime in REGIMES:
        for seed in range(start, start+16):
            row = run(seed, regime)
            rows.append(row)
            if args.log:
                print(json.dumps(row), file=args.log, flush=True)
    report(rows)
