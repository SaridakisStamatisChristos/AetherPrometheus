"""Frozen-population causal interventions on new climates. Never fed back."""
import argparse
from collections import Counter
import json
from random import Random

from emergence import act, advance, climate, founders


def assay(state, seed, regime, days=48, intervention=None):
    agents = [dict(a, memory=0) for a in state["agents"]]
    mark, writer = 0, -1
    totals = Counter()
    for day in range(1, days + 1):
        rich = climate(seed if regime == "fixed" else f"assay/{seed}", day, regime)
        rng = Random(f"assay-order/{seed}/{day}")
        rng.shuffle(agents)
        for a in agents:
            noise = rng.getrandbits(16)
            out = act(a, rich, mark, writer, noise,
                      scrambled=regime == "decoy" or intervention == "feedback",
                      mute=intervention == "public", erase=intervention == "private",
                      isolate=intervention == "external")
            totals["turns"] += 1
            totals["costly_draw"] += bool(out["small"])
            totals["net"] += out["delta"]
            totals["external_read"] += out["read"] not in (None, -1, a["id"])
            totals["successful"] += out["large"] == rich
            if intervention:
                mark, writer = out["mark"], out["writer"]
                a["memory"] = out["memory"]
                continue
            for key, switches in (("feedback", dict(scrambled=True)),
                                  ("private", dict(erase=True)), ("public", dict(mute=True))):
                alt = act(a, rich, mark, writer, noise, **dict({"scrambled": regime == "decoy"}, **switches))
                totals[key] += out["delta"] - alt["delta"]
                totals[key + "_switch"] += out["large"] != alt["large"]
            mark, writer = out["mark"], out["writer"]
            a["memory"] = out["memory"]
    return {k: v / max(1, totals["turns"]) for k, v in totals.items() if k != "turns"}


def campaign(start, log=None):
    for regime in ("fixed", "volatile", "seasonal", "decoy"):
        rows = []
        for seed in range(start, start+16):
            state = founders(seed)
            initial = assay(state, seed, regime)
            for day in range(1, 401):
                advance(state, seed, day, regime)
            final = assay(state, seed, regime)
            for channel in ("feedback", "private", "public", "external"):
                alt = assay(state, seed, regime, intervention=channel)
                final[channel + "_effect"] = final.get("net", 0) - alt.get("net", 0)
            transfer = assay(state, seed, "volatile")
            row = dict(seed=seed, regime=regime, initial=initial, final=final,
                       transfer=transfer, population=len(state["agents"]), state=state)
            rows.append(row)
            if log:
                print(json.dumps(row), file=log)
        def mean(group, k):
            return round(sum(r[group].get(k, 0) for r in rows)/len(rows), 4)
        assert len(rows) == 16
        if regime == "decoy":
            assert all(r["final"].get("feedback_effect") == 0 for r in rows)
        print(regime, "survived", sum(bool(r["population"]) for r in rows),
              "initial", mean("initial","net"), "final",
              {k: mean("final",k) for k in ("net","successful","costly_draw","feedback",
                "feedback_switch","feedback_effect","private_effect","public_effect","external_effect","external_read")},
              "volatile transfer", mean("transfer","net"), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--holdout", action="store_true")
    parser.add_argument("--log", type=argparse.FileType("w"))
    args = parser.parse_args()
    campaign(120000 if args.holdout else 110000, args.log)
