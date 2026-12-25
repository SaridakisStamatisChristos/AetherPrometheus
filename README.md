# AetherPrometheus · v6.0 · When a law breaks

[![Discovery](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml/badge.svg)](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml)

**Can an observer discover where an old law stops working?**

In experiment 40000, Prometheus found that its old prediction should be
reversed whenever sensors 0, 2 and 6 were off and sensor 4 was on.
That condition covers 16 inputs. It saw eight of them after the change
and predicted the other eight correctly. The revised law matched the
simulator on all 256 inputs.

## Run locally

From the repository root with Python 3.10+ and its standard library.

```sh
python3 experiments/language/revision_checks.py
python3 experiments/language/paradigms.py --log revisions.jsonl
```

The [coordinator](experiments/language/paradigms.py) records the source
vocabulary, original tree, base history, new interventions, proposed
conditions and independent verdict. The active records include a fresh
v5 fit when available. Inspect the example with

```sh
python3 - <<'PY'
import json
with open("revisions.jsonl") as stream:
    r = next(t for t in map(json.loads, stream) if t["seed"] == 40000
             and t["family"] == "region" and t["mode"] == "active")
print(r["guards"], r["unseen_corrections"], r["status"])
PY
```

## From contradiction to a revised law

1. The v4 observer learns definitions from 160 source readings. The v5
   committee uses 64 initial measurements and 16 adaptive probes to
   propose a base law. Missing proposals count as abstentions throughout.
2. A separate [revision observer](experiments/language/revision.py) receives
   the proposed tree and takes 64 more measurements. It sees neither the
   world family nor the simulator. The shift experiments tell it when a
   new observation period starts. They do not tell it whether a change occurred.
3. When observations contradict the tree, the active policy varies one
   sensor at a time around a contradiction and challenges the opposite
   corner of a proposed region. Remaining probes use a shuffled order.
4. Prometheus forms conditions on subsets of sensors that separate errors
   from agreements. Starting at the lowest uncovered error, it greedily
   covers the most errors, breaking ties by fewer conditions on individual
   sensors. It reverses the old output once if any condition matches.
   A pair [mask, value] matches when `(input & mask) == value`.
   An empty list keeps the law. A null result means abstention.
5. The judge independently evaluates every input after submission.
   A correct revision must also predict all unobserved inputs exactly.

## Experiments

The two shift cohorts use seeds 40000–40063 and 50000–50063.
Each seed supplies a shared base to five separate environments.
The table reports exact laws out of 128 per row, including abstentions
in the denominator. The active column also shows the two cohort counts.

| Environment | v5 refit | Memorize | Random revision | Active revision |
| --- | ---: | ---: | ---: | ---: |
| Stable | 61 | 122 | 122 | 122 (59 + 63) |
| One region | 0 | 0 | 110 | 121 (58 + 63) |
| Two sensors related under a third condition | 0 | 0 | 122 | 120 (57 + 63) |
| Union of disjoint regions | 0 | 0 | 119 | 122 (59 + 63) |
| Independent random flips | 0 | 0 | 0 | 0 (0 + 0) |

Memorization patches only measured failures of the old law. The v5 refit
uses the original vocabulary and the same new readings as active revision,
without retaining the old tree. This comparison therefore combines model
retention and a broader grammar. Random revision retains the tree and
changes only probe selection. The fixed shuffle makes policy comparisons
reproducible across simulator seeds.

On structured changes active revision produced **363 exact, 6 wrong and
15 abstained**. Every exact revision corrected at least one unmeasured
input in the new period. Random revision recovered 351. Active abstained
on all 128 random controls, including five missing base laws.

### Replay of the original v5 exceptions

We restored seeds 30000–30063 with one exceptional input present from
the start. Here the observer keeps all 80 original measurements and
takes 64 additional distinct readings when a base is available.
Active revision recovered 14 laws, submitted 32 incorrect laws and
abstained on 18. Memorization recovered 15. Random revision and the v5
refit recovered zero. No exact active repair predicted a previously
unseen exception. An arbitrary isolated flip can evade every sampled input.

### Scope

The observer learns the conditions and chooses whether to revise.
The conditional reversal operation, eight binary sensors and maximum of
four regions are supplied by the implementation. This is a bounded form
of paradigm change. It cannot infer arbitrary new scientific languages,
detect unknown change times or guarantee recovery from sparse evidence.

## Earlier laboratories

[Epistemology](docs/epistemology.md) · [Language invention](docs/language.md) ·
[Blind observer](docs/unknown.md) · [Open frontier](docs/frontier.md) ·
[Integrated observatory](docs/observatory.md)
