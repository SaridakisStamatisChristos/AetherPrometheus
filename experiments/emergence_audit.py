"""Measure behavioral phenotypes without selecting or rewarding them."""
import argparse
from collections import Counter
import json

from emergence import act, founders


def responsive(agent):
    # Hold the program, register and public mark fixed. Intervene only on the world.
    clean = dict(agent, memory=0)
    for rich in (0, 1):
        turn = act(clean, rich, 0, -1, 0)
        if not turn["small"] or turn["large"] != rich:
            return False
    return True


def audit(rows):
    results = {}
    seen = set()
    for row in rows:
        key = row["regime"], row["seed"]
        assert key not in seen
        seen.add(key)
        c = results.setdefault(row["regime"], Counter())
        agents = row["state"]["agents"]
        assert len(agents) == row["population"]
        c["worlds"] += 1
        c["founders"] += sum(responsive(a) for a in founders(row["seed"])["agents"])
        if not any(responsive(a) for a in founders(row["seed"])["agents"]):
            c["absent_at_start"] += 1
            c["appeared"] += any(responsive(a) for a in agents)
        c["living"] += len(agents)
        c["responsive"] += sum(responsive(a) for a in agents)
        c["feedback_positive"] += row["final"]["feedback_effect"] > 0
        c["external_positive"] += row["final"]["external_effect"] > 0
    assert len(results) == 4 and all(c["worlds"] == 16 for c in results.values())
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("log", type=argparse.FileType("r"))
    for name, result in audit(map(json.loads, parser.parse_args().log)).items():
        print(name, dict(result))
