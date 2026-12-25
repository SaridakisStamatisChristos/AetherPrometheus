"""Blind paired comparison with calibration frozen before the holdout."""
import argparse
from collections import Counter, defaultdict
from contextlib import closing
import json
from pathlib import Path
from random import Random

from campaign import Observer, instrument, predict, words, borrowed

HERE = Path(__file__).resolve().parent


def trial(observer, truth, samples, library, policy, budget=16):
    packet = [samples, library, policy, budget]
    trace = []
    observed = dict(samples)
    for _ in range(budget):
        question = observer.exchange(packet)
        x = question["probe"]
        if type(x) is not int or not 0 <= x < 256 or x in observed:
            raise ValueError("invalid intervention")
        packet = observed[x] = truth[x]
        trace.append([x, packet, question["members"]])
    result = observer.exchange(packet)
    result["trace"] = trace
    tree = result["tree"]
    if tree:
        assert all(predict(tree, i) == y for i, y in observed.items())
    first = result["first"]
    result["withdrawn"] = next((x for x, y, _ in trace
                                if first and predict(first, x) != y), None)
    return result


def verdict(tree, truth):
    if not tree:
        return "abstain"
    return "exact" if all(predict(tree, i) == y for i, y in enumerate(truth)) else "wrong"


def experiments(seeds):
    with closing(Observer(HERE / "lexicon.py")) as v4, closing(
            Observer(HERE / "inquiry.py", [HERE / "lexicon.py"])) as v5:
        for seed in seeds:
            source = instrument(seed, "source")
            ids = Random(f"probe-{seed}-source").sample(range(256), 160)
            prior = v4.exchange([[[i, source[i]] for i in ids], "invent", []])
            library = sorted(words(prior["tree"]))
            for family in ("transfer", "nested", "exception"):
                truth = instrument(seed, "transfer" if family == "exception" else family)
                if family == "exception":
                    truth[Random(seed).randrange(256)] ^= 1
                ids = Random(f"probe-{seed}-{family}").sample(range(256), 80)
                samples = [[i, truth[i]] for i in ids]
                unseen = [i for i in range(256) if i not in ids[:64]]
                Random(501).shuffle(unseen)
                samples = samples[:64] + [[i, truth[i]] for i in unseen[:16]]
                baseline = v4.exchange([samples, "transfer", library])
                yield seed, family, "v4", samples, library, baseline, truth
                for policy in ("random", "active"):
                    result = trial(v5, truth, samples[:64], library, policy)
                    yield seed, family, policy, samples[:64], library, result, truth


def certify(tree, observed, read):
    """Test only unseen inputs. A failure ends certification immediately."""
    cost = 0
    for x in range(256):
        if x not in observed:
            cost += 1
            y = read(x)
            if predict(tree, x) != y:
                return cost, [x, y]
    return cost, None


def confidence(history, group):
    past = history.get(group, {})
    return (1 + past.get("exact", 0)) / (2 + sum(past.values()))


def run(seeds, log=None, calibration=None, certify_all=False):
    counts = defaultdict(Counter)
    history = defaultdict(Counter)
    for seed, family, policy, samples, library, result, truth in experiments(seeds):
        tree = result["tree"]
        score = verdict(tree, truth)
        key = family + "/" + policy
        counts[key][score] += 1
        if policy != "v4":
            if result["withdrawn"] is not None:
                counts[key]["withdrawn"] += 1
                if borrowed(result["first"]):
                    counts[key]["prior_retracted"] += 1
            if tree:
                group = (policy, result["state"], borrowed(tree))
                history[group][score] += 1
                if calibration is not None:
                    trust = confidence(calibration, group)
                    result["trust"] = trust
                    if trust < 2 / 3:
                        score = "abstain"
            if calibration is not None:
                counts[key + "/screened"][score] += 1
                if certify_all and score != "abstain":
                    observed = set(dict(samples)) | {x for x, _, _ in result["trace"]}
                    cost, failed = certify(tree, observed, truth.__getitem__)
                    result.update(extra=cost, witness=failed, certified=failed is None)
                    assert (failed is None) == (score == "exact")
                    counts[key + "/screened"]["extra"] += cost
                    counts[key + "/screened"]["certified"] += int(failed is None)
        if log:
            print(json.dumps(dict(seed=seed, family=family, policy=policy, samples=samples,
                                  library=library, verdict=verdict(tree, truth),
                                  published=score, **result)), file=log)
    for key, metrics in counts.items():
        print(key, dict(metrics))
    return history, counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--log", type=argparse.FileType("w"))
    parser.add_argument("--certify", action="store_true")
    args = parser.parse_args()
    print("CALIBRATION")
    calibration, _ = run(range(20000, 20064), args.log)
    for group, values in sorted(calibration.items()):
        print(group, dict(values))
    print("HOLDOUT")
    _, counts = run(range(30000, 30064), args.log, calibration, args.certify)
    assert len(counts) == 15
    for row in counts.values():
        assert sum(row[k] for k in ("exact", "wrong", "abstain")) == 64
    assert counts["transfer/active"]["exact"] >= 50
    assert counts["nested/active"]["exact"] >= 40
