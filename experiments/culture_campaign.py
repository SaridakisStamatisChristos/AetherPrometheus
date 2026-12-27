"""Paired history experiment. Independent pair is the unit of analysis."""
import argparse
import json
from math import comb
from statistics import mean

from culture import ARMS, DAYS, SIZE, orientation, relay, source


def experiment(seed, origin):
    pair = [source(2 * seed + i, origin) for i in range(2)]
    return dict(seed=seed, origin=origin, initial=list(map(orientation, pair)),
                arms={arm: relay(pair, seed, arm) for arm in ARMS})


def summary(rows, arm):
    wins = losses = 0
    hits = []
    opposite = 0
    for row in rows:
        a, b = row["initial"]
        last = row["arms"][arm][-1]
        x, y = map(orientation, last["weights"])
        hits.append(sum(last["hits"]) / (2 * SIZE * DAYS))
        if a * b < 0:
            opposite += 1
            wins += (a*x > 0 and b*y > 0)
            losses += (a*x < 0 and b*y < 0)
    # Conditional on opposite sources and opposite endpoints, exchanging
    # source signs is symmetric under the no-history null.
    n = wins + losses
    p = sum(comb(n, k) for k in range(wins, n + 1)) / 2**n
    return dict(opposite=opposite, retained=wins, reversed=losses,
                other=opposite-wins-losses, accuracy=round(mean(hits), 6), p=p)


def campaign(start, log):
    for origin in ("blank", "evolved"):
        rows = []
        for seed in range(start, start + 64):
            row = experiment(seed, origin)
            rows.append(row)
            if log:
                print(json.dumps(row, separators=(",", ":")), file=log)
        for arm in ARMS:
            print(origin, arm, summary(rows, arm), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--holdout", action="store_true")
    parser.add_argument("--log", type=argparse.FileType("w"))
    args = parser.parse_args()
    campaign(220000 if args.holdout else 210000, args.log)
