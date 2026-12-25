"""Blind language induction and transfer on finite binary instruments."""
import argparse
from collections import Counter
from contextlib import closing

import json
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unknown"))
from blind import Observer


def operator(rng, n):
    while True:
        t = [rng.randrange(2) for _ in range(2**n)]
        if all(any(v != t[i ^ (1 << j)] for i, v in enumerate(t)) for j in range(n)):
            return t


def instrument(seed, family):
    rng = Random(f"definitions-{seed}")
    a, b = operator(rng, 3), operator(rng, 3)
    rng = Random(f"world-{seed}-{family}")
    order = rng.sample(range(8), 8)
    c = operator(rng, 3)
    root = operator(rng, 4)
    if family == "unstructured":
        return operator(rng, 8)
    out = []
    for x in range(256):
        bits = [x >> i & 1 for i in order]
        def index(seq):
            return sum(v << i for i, v in enumerate(seq))
        u = a[index(bits[:3])]
        v = b[index(bits[3:6])]
        if family == "simple":
            y = root[index(bits[:4])]
        elif family == "nested":
            y = root[index([c[u + 2*bits[3] + 4*bits[4]]] + bits[5:])]
        else:
            y = root[index([u, v] + bits[6:])]
        out.append(y)
    return out


def words(tree):
    if isinstance(tree, int) or tree is None:
        return set()
    result = {tree["word"]} if "word" in tree else set()
    for arg in tree["args"]:
        result.update(words(arg))
    return result


def predict(tree, x):
    if type(tree) is int:
        assert 0 <= tree < 8
        return x >> tree & 1
    args = tree["args"]
    table = tree.get("word", tree.get("table"))
    assert len(args) <= 4 and len(table) == 2**len(args) and set(table) <= set("01")
    return int(table[sum(predict(v, x) << i for i, v in enumerate(args))])


def render(tree):
    if type(tree) is int:
        return f"x{tree}"
    name = "C" + str(int(tree["word"][::-1], 2)) if "word" in tree else "T[" + tree["table"] + "]"
    return name + "(" + ", ".join(map(render, tree["args"])) + ")"


def borrowed(tree):
    return isinstance(tree, dict) and (tree.get("borrowed", False) or
        any(borrowed(arg) for arg in tree["args"]))


def run(seeds, log=None):
    counts = {}
    reused = Counter()
    with closing(Observer(Path(__file__).with_name("lexicon.py"))) as observer:
        unrelated = []
        for seed in seeds:
            # Bootstrap the control with an independent source.
            if not unrelated:
                other = instrument(seed + 50000, "source")
                ids = Random(seed).sample(range(256), 160)
                previous = observer.exchange([[[i, other[i]] for i in ids], "invent", []])
                unrelated = sorted(words(previous["tree"]))
            library = []
            for family in ("source", "transfer", "nested", "simple", "unstructured"):
                truth = instrument(seed, family)
                budget = 64 if family == "transfer" else 160
                probes = Random(f"probe-{seed}-{family}").sample(range(256), budget)
                samples = [[i, truth[i]] for i in probes]
                modes = ["fixed", "invent"]
                if family == "transfer":
                    modes.extend(["unrelated", "transfer"])
                for mode in modes:
                    prior = {"transfer": library, "unrelated": unrelated}.get(mode, [])
                    result = observer.exchange([samples, "transfer" if mode == "unrelated" else mode, prior])
                    tree = result["tree"]
                    vocab = sorted(words(tree))
                    if family == "source" and mode == "invent":
                        library = vocab
                    key = family + "/" + mode
                    metrics = counts.setdefault(key, Counter())
                    mismatch = None
                    if tree is None:
                        verdict = "abstain"
                    else:
                        predictions = [predict(tree, x) for x in range(256)]
                        assert all(predictions[i] == truth[i] for i in probes)
                        mismatch = next((i for i in range(256) if predictions[i] != truth[i]), None)
                        verdict = "exact" if mismatch is None else "wrong"
                        if verdict == "exact" and borrowed(tree):
                            reused[key] += 1
                    metrics[verdict] += 1
                    if log:
                        print(json.dumps(dict(seed=seed, family=family, mode=mode, samples=samples,
                            library=prior, verdict=verdict, counterexample=mismatch,
                            expression=render(tree) if tree else None, **result)), file=log)
            unrelated = library
    for key, metrics in counts.items():
        print(key, dict(metrics), "exact_with_reuse", reused[key])
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--holdout", action="store_true")
    parser.add_argument("--log", type=argparse.FileType("w"))
    args = parser.parse_args()
    start = 10000 if args.holdout else 0
    results = run(range(start, start + 64), args.log)
    assert all(sum(counts.values()) == 64 for counts in results.values())
    assert results["simple/fixed"]["exact"] == 64
    assert results["unstructured/invent"]["abstain"] == 64
    for family in ("source", "nested"):
        assert results[family + "/fixed"]["exact"] == 0
        assert results[family + "/invent"]["exact"] >= 40
