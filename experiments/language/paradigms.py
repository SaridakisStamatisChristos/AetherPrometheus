"""Reproduce the v5 exception cohort, then test conditional revisions under shifts."""
import argparse
from collections import Counter, defaultdict
from contextlib import closing
import json
from random import Random

from campaign import Observer, instrument, predict, words
from epistemology import HERE, trial, verdict


def shift(base, seed, family):
    rng = Random(f"change/{seed}")
    a, b, c, d, e = rng.sample(range(8), 5)
    pattern = rng.randrange(256)
    changes = []
    for x in range(256):
        bits = [(x ^ pattern) >> i & 1 for i in (a, b, c, d, e)]
        p, q, r, s, t = bits
        if family == "stable":
            flip = False
        elif family == "region":
            flip = not (p or q or r or s)
        elif family == "relation":
            flip = (p == q and not r)
        elif family == "union":
            flip = (not p and not q and not r) or (p and s and t)
        elif family == "noise":
            flip = rng.randrange(4) == 0
        else:
            raise ValueError(family)
        changes.append(flip)
    return [int(y ^ change) for y, change in zip(base, changes)]


def initial(seed, family, source_observer, committee):
    source = instrument(seed, "source")
    ids = Random(f"probe-{seed}-source").sample(range(256), 160)
    prior = source_observer.exchange([[[i, source[i]] for i in ids], "invent", []])
    truth = instrument(seed, "transfer")
    if family == "exception":
        truth[Random(seed).randrange(256)] ^= 1
    ids = Random(f"probe-{seed}-{family}").sample(range(256), 80)
    samples = [[i, truth[i]] for i in ids[:64]]
    result = trial(committee, truth, samples, sorted(words(prior["tree"])), "active")
    return truth, result["tree"], samples + [row[:2] for row in result["trace"]], sorted(words(prior["tree"]))


def revise(observer, tree, truth, previous, mode, budget=64):
    packet = [tree, previous, mode, budget]
    seen = dict(previous)
    trace = []
    for _ in range(budget):
        request = observer.exchange(packet)
        x = request["probe"]
        if type(x) is not int or x in seen or not 0 <= x < 256:
            raise ValueError("invalid intervention")
        packet = seen[x] = truth[x]
        trace.append([x, packet])
    answer = observer.exchange(packet)
    corrections = {x for x, y in seen.items() if predict(tree, x) != y}
    assert corrections == set(answer["exceptions"])
    guards = answer["guards"]
    if guards is None:
        return trace, None, "abstain", 0
    assert len(guards) <= 4
    changed = {x for x in range(256) if any(
        all((x >> i & 1) == (value >> i & 1) for i in range(8) if mask >> i & 1)
        for mask, value in guards)}
    assert changed.intersection(seen) == corrections
    errors = {x for x in range(256) if truth[x] != predict(tree, x)}
    exact = errors == changed
    return trace, guards, "exact" if exact else "wrong", len(changed - seen.keys()) if exact else 0


def run(seeds, replay=False, log=None):
    counts = defaultdict(Counter)
    with closing(Observer(HERE / "lexicon.py")) as source, closing(
            Observer(HERE / "inquiry.py", [HERE / "lexicon.py"])) as committee, closing(
            Observer(HERE / "revision.py")) as learner:
        for seed in seeds:
            base, tree, history, library = initial(seed, "exception" if replay else "transfer",
                                          source, committee)
            families = ["exception"] if replay else ["stable", "region", "relation", "union", "noise"]
            for family in families:
                truth = base if replay else shift(base, seed, family)
                previous = history if replay else []
                errors = {x for x in range(256) if tree and predict(tree, x) != truth[x]}
                row = counts[family]
                row["worlds"] += 1
                if tree is None:
                    row["no_base"] += 1
                elif not errors:
                    row["unchanged_exact"] += 1
                for mode in ("random", "active"):
                    trace, guards, status, novel = [], None, "abstain", 0
                    refit = None
                    if tree:
                        trace, guards, status, novel = revise(learner, tree, truth, previous, mode)
                        if mode == "active":
                            # Same target observations, original v5 vocabulary and no extra probes.
                            refit = trial(committee, truth, previous + trace, library, "active", 0)["tree"]
                        seen = dict(previous + trace)
                        if errors.issubset(seen):
                            row[mode + "_memorized_exact"] += 1
                    if mode == "active":
                        row["refit_" + verdict(refit, truth)] += 1
                    row[mode + "_" + status] += 1
                    if novel:
                        row[mode + "_generalized"] += 1
                        row[mode + "_unseen_inputs"] += novel
                    if log:
                        print(json.dumps(dict(seed=seed, family=family, mode=mode, tree=tree,
                            history=history, trace=trace, guards=guards, refit=refit, library=library, status=status,
                            unseen_corrections=novel)), file=log)
    for family, metrics in counts.items():
        print(family, dict(metrics), flush=True)
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--log", type=argparse.FileType("w"))
    args = parser.parse_args()
    replay = run(range(30000, 30064), True, args.log)["exception"]
    assert replay["no_base"] == 18 and replay["active_exact"] >= 10
    for start in (40000, 50000):
        print("SHIFT", start, flush=True)
        results = run(range(start, start + 64), False, args.log)
        for row in results.values():
            for mode in ("random", "active", "refit"):
                assert sum(row[mode + "_" + s] for s in ("exact", "wrong", "abstain")) == 64
        for family in ("region", "relation", "union"):
            assert results[family]["active_generalized"] >= 50
        assert results["noise"]["active_abstain"] >= 60
