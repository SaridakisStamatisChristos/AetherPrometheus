"""Audit an ecology log and trace successful predictions to their ancestors."""
import argparse
from collections import Counter, defaultdict
import json


def audit(records):
    totals = defaultdict(Counter)
    ancestry = {}
    for entry in records:
        if entry["policy"] != "evolve":
            continue
        stream = entry["stream"]
        key = entry["seed"], stream
        stats = totals[stream]
        if entry["step"] == 0:
            ancestry[key] = {i: (0, words, []) for i, words in enumerate(entry["founders"])}
        live = ancestry[key]
        leader = entry["submission"]["leader"]
        depth, vocabulary, inherited = live[leader]
        word = entry["submission"]["law"][1]
        assert word in vocabulary
        stats["rounds"] += 1
        stats["test_errors"] += entry["errors"]
        if entry["exact"]:
            stats["exact"] += 1
            stats["exact_using_inherited"] += int(word in inherited)
            stats["exact_epoch_" + str(entry["step"] // 24)] += 1
        event = entry["event"]
        if event:
            assert event["streak"] >= 3
            del live[event["retired"]]
            parents = event["parents"]
            for parent, term in zip(parents, event["inherited"], strict=True):
                assert term in live[parent][1] and term in event["words"]
            depth = 1 + max(live[p][0] for p in parents)
            assert event["child"] not in live
            live[event["child"]] = depth, event["words"], event["inherited"]
            stats["max_depth"] = max(depth, stats["max_depth"])
            stats["retirements"] += 1
        assert len(live) == 8
    return totals


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("log", type=argparse.FileType("r"))
    for name, metrics in audit(map(json.loads, parser.parse_args().log)).items():
        print(name, dict(metrics))
