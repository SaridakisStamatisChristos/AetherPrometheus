"""Reconstruct journal admissions, citation histories and population resets."""
import argparse
from collections import Counter, defaultdict
import json

from ecology import predict, world


def audit(rows):
    results = defaultdict(Counter)
    state = {}
    for row in rows:
        seed, stream, step = row["seed"], row["stream"], row["step"]
        key = seed, stream, row["budget"]
        expected, archive = state.get(key, (0, []))
        assert step == expected
        birth = step - step % 12
        if step == birth:
            assert row["papers"]["teams"] == row["papers"]["reset"]
        for paper in row["papers"]["archive"]:
            if paper["citation"] is not None:
                assert any(r["step"] == paper["citation"] and r["word"] == paper["law"][1]
                           for r in archive)
        decision = row["decisions"]["archive"]
        papers = row["papers"]["archive"]
        winner = decision["winner"]
        paper = papers[winner]
        reviewers = [i ^ 2 for i in paper["authors"]]
        truth = world(seed, stream, step)[0]
        votes = [sum(predict(paper["law"], x) != truth[x] for x in row["designs"][i][-8:])
                 for i in reviewers]
        assert decision["reviews"][winner] == dict(reviewers=reviewers, errors=votes)
        if not sum(votes):
            word = paper["law"][1]
            record = dict(step=step, word=word, authors=paper["authors"])
            archive = [record] + [r for r in archive if r["word"] != word][:5]
        assert archive == row["records"]
        state[key] = step + 1, archive
        stats = results[row["budget"], stream]
        a, b = [row["scores"][name]["exact"] for name in ("archive", "reset")]
        stats["gained"] += a and not b
        stats["lost"] += b and not a
        stats["rounds"] += 1
        if paper["citation"] is not None and paper["citation"] < birth:
            stats["older_citations"] += 1
            stats["older_exact"] += a
    assert state and all(step == 72 for step, _ in state.values())
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("log", type=argparse.FileType("r"))
    for label, totals in audit(map(json.loads, parser.parse_args().log)).items():
        print(label, dict(totals))
