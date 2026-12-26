"""Audit phenotype counts and pair interventions at the world level."""
import argparse
from collections import Counter
import json
from random import Random
from statistics import mean

from lifetime import REGIMES, founders
from lifetime_campaign import phenotypes


def interval(differences):
    rng = Random(11011)
    draws = sorted(sum(rng.choices(differences, k=16))/16 for _ in range(5000))
    return tuple(round(100*x, 2) for x in (mean(differences), draws[124], draws[4874]))


def paired(rows, mode):
    diffs = [(sum(r["tests"]["intact"]) - sum(r["tests"][mode])) / 8 for r in rows]
    return sum(d > 0 for d in diffs), interval(diffs)


def audit(rows):
    assert len(rows) == 64 and len({r["seed"] for r in rows}) == 16
    for regime in REGIMES:
        group = [r for r in rows if r["regime"] == regime]
        assert len(group) == len({r["seed"] for r in group}) == 16
        summary = Counter()
        for row in group:
            assert row["days"] == 500
            assert row["before"] == phenotypes(founders(row["seed"]))
            assert row["final"] == phenotypes(row["state"])
            assert all(len(v) == 8 and all(0 <= s <= 1 for s in v)
                       for v in row["tests"].values())
            agents = row["state"]["agents"]
            assert len({a["id"] for a in agents}) == len(agents)
            assert all(0 < a["energy"] < 54 and a["parent"] < a["id"] for a in agents)
            summary["extinct"] += not agents
            if not row["before"]["reversal"]:
                summary["absent"] += 1
                summary["appeared"] += row["final"]["reversal"] > 0
        print(regime, dict(summary), {mode: paired(group, mode)
              for mode in ("erase", "receipt", "mute", "scramble")})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("log", type=argparse.FileType("r"))
    audit(list(map(json.loads, parser.parse_args().log)))
