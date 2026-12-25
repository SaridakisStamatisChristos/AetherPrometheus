"""Blind, paired civilization trials. Restart after every twelve rounds."""
import argparse
from collections import Counter, defaultdict
from contextlib import closing
import json
from pathlib import Path
from random import Random

from campaign import Observer
from ecology import predict, world
from society import POLICIES

HERE = Path(__file__).resolve().parent


def experiment(seed, stream, budget=16, start=0, records=None):
    records = records or []
    for birth in range(start, 72, 12):
        # No private notebook or fitted model crosses this process boundary.
        with closing(Observer(HERE / "society.py", [HERE / "evolution.py"])) as lab:
            ready = lab.exchange([f"{seed}/{birth}", records])
            assert ready == "ready"
            for step in range(birth, birth + 12):
                truth = world(seed, stream, step)[0]
                ids = list(range(256))
                Random(f"pool8/{seed}/{step}").shuffle(ids)
                pools = [ids[i::4] for i in range(4)]
                designs = lab.exchange([step, pools, budget])
                for chosen, pool in zip(designs, pools, strict=True):
                    assert len(chosen) == len(set(chosen)) == budget + 8 and set(chosen) <= set(pool)
                train = [[[x, truth[x]] for x in d[:budget]] for d in designs]
                valid = [[[x, truth[x]] for x in d[budget:]] for d in designs]
                hidden = set(ids).difference(*designs)
                assert len(hidden) == 256 - 4 * (budget + 8)
                papers = lab.exchange(train)
                decisions, updated = lab.exchange(valid)
                assert set(papers) == set(decisions) == set(POLICIES)
                scores = {}
                for policy in POLICIES:
                    decision = decisions[policy]
                    idx = decision["winner"]
                    for candidate, review in zip(papers[policy], decision["reviews"], strict=True):
                        authors = candidate["authors"]
                        law = candidate["law"]
                        assert sum(predict(law, x) != y for i in authors for x, y in train[i]) == law[0]
                        reviewers = authors if policy == "solo" else [i ^ 2 for i in authors]
                        assert review["reviewers"] == reviewers
                        assert review["errors"] == [
                            sum(predict(law, x) != y for x, y in valid[i]) for i in reviewers]
                    winner = papers[policy][idx]
                    law = winner["law"]
                    errors = {x for x in ids if predict(law, x) != truth[x]}
                    cited = winner["citation"]
                    if cited is not None and policy == "archive":
                        assert any(r["step"] == cited and r["word"] == law[1] for r in records)
                    scores[policy] = dict(exact=not errors, mistakes=len(errors & hidden),
                        accepted=not sum(decision["reviews"][idx]["errors"]),
                        inherited=cited is not None and cited < birth)
                assert len(updated) <= 6
                records = updated
                yield dict(seed=seed, budget=budget, stream=stream, step=step, designs=designs,
                           papers=papers, decisions=decisions, records=records, scores=scores)


def run(seeds, log=None, budget=16):
    totals = defaultdict(Counter)
    for stream in ("stable", "return", "fresh"):
        for seed in seeds:
            for row in experiment(seed, stream, budget):
                for policy, score in row["scores"].items():
                    c = totals[stream, policy]
                    c.update(score)
                    c["rounds"] += 1
                    c["false_accept"] += score["accepted"] and not score["exact"]
                    c["inherited_exact"] += score["exact"] and score["inherited"]
                if log:
                    print(json.dumps(row), file=log)
        for policy in POLICIES:
            c = totals[stream, policy]
            print(budget, stream, policy, c["rounds"], c["exact"],
                  round(100*(1-c["mistakes"]/((256 - 4*(budget+8))*c["rounds"])), 2),
                  c["accepted"], c["false_accept"], c["inherited_exact"], flush=True)
    return totals


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--holdout", action="store_true")
    parser.add_argument("--log", type=argparse.FileType("w"))
    args = parser.parse_args()
    first = 100000 if args.holdout else 90000
    for budget in (8, 16):
        totals = run(range(first, first + 8), args.log, budget)
        assert len(totals) == 15
        for (stream, policy), c in totals.items():
            assert c["rounds"] == 576
            assert c["accepted"] == c["exact"] + c["false_accept"]
            if policy != "archive":
                assert not c["inherited_exact"]
        if budget == 8:
            assert totals["stable", "archive"]["inherited_exact"] > 0
