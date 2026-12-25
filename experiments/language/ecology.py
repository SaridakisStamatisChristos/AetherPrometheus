"""Prequential evaluation. Hidden outcomes never enter the observer."""
import argparse
from collections import Counter
from contextlib import closing
import json
from pathlib import Path
from random import Random

from campaign import Observer, operator

ROUNDS = 72
POLICIES = ("frozen", "random", "inherit", "induce", "evolve", "universal")


def world(seed, stream, step):
    epoch = {"stable": 0, "return": int(24 <= step < 48), "fresh": step}[stream]
    pool = Random(f"pool/{seed}/{epoch}")
    concepts = []
    while len(concepts) < 3:
        t = operator(pool, 3)
        table = [y ^ t[0] for y in t]
        if table not in concepts:
            concepts.append(table)
    rng = Random(f"layout/{seed}/{step}")
    word = rng.choice(concepts)
    a, b, c, d = rng.sample(range(8), 4)
    a, b, c = sorted((a, b, c))
    flip = rng.randrange(2)
    truth = []
    for x in range(256):
        bits = [x >> i & 1 for i in range(8)]
        truth.append(word[bits[a] + 2*bits[b] + 4*bits[c]] ^ bits[d] ^ flip)
    ids = rng.sample(range(256), 256)
    return truth, ids[:20], ids[20:52], ids[52:]


def predict(law, x):
    _, word, axes, sensor, invert = law
    index = sum(((x // 2**axis) % 2) * 2**j for j, axis in enumerate(axes))
    return ((word >> index) & 1) ^ ((x >> sensor) & 1) ^ invert


def run(seeds, log=None):
    counts = Counter()
    with closing(Observer(Path(__file__).with_name("evolution.py"))) as observer:
        for stream in ("stable", "return", "fresh"):
            for seed in seeds:
                founders = observer.exchange([seed, ROUNDS])
                archives = {p: dict(enumerate(founders)) for p in POLICIES[:-1]}
                for step in range(ROUNDS):
                    truth, train, valid, test = world(seed, stream, step)
                    proposals = observer.exchange([[i, truth[i]] for i in train])
                    changes = observer.exchange([[i, truth[i]] for i in valid])
                    for p in POLICIES:
                        result = proposals[p]
                        law = result["law"]
                        assert sum(predict(law, x) != truth[x] for x in train) == law[0]
                        mistakes = sum(predict(law, x) != truth[x] for x in test)
                        exact = not mistakes and not law[0] and all(
                            predict(law, x) == truth[x] for x in valid)
                        event = changes.get(p)
                        if p != "universal":
                            live = archives[p]
                            assert len(live) == 8 and law[1] in live[result["leader"]]
                            for member, candidate in zip(live, result["laws"], strict=True):
                                assert candidate[1] in live[member]
                            if event:
                                assert event["streak"] >= 3 and event["child"] not in live
                                del live[event["retired"]]
                                for parent, word in zip(event["parents"], event["inherited"], strict=True):
                                    assert word in live[parent] and word in event["words"]
                                live[event["child"]] = event["words"]
                        key = stream, p
                        counts[key, "trials"] += 1
                        counts[key, "exact"] += exact
                        counts[key, "errors"] += mistakes
                        counts[key, "births"] += event is not None
                        if log:
                            print(json.dumps(dict(seed=seed, stream=stream, step=step,
                                policy=p, founders=founders if step == 0 else None,
                                submission=result, event=event, errors=mistakes, exact=exact)), file=log)
            for p in POLICIES:
                key = stream, p
                n = counts[key, "trials"]
                print(stream, p, n, counts[key, "exact"],
                      round(100*(1-counts[key, "errors"]/(204*n)), 2),
                      counts[key, "births"], flush=True)
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--holdout", action="store_true")
    parser.add_argument("--log", type=argparse.FileType("w"))
    args = parser.parse_args()
    start = 80000 if args.holdout else 70000
    results = run(range(start, start + 8), args.log)
    for stream in ("stable", "return", "fresh"):
        for policy in POLICIES:
            assert results[(stream, policy), "trials"] == 8 * ROUNDS
        assert results[(stream, "frozen"), "births"] == 0
        assert results[(stream, "evolve"), "births"] > 0
    assert results[("stable", "evolve"), "exact"] > results[("stable", "frozen"), "exact"]
