# AetherPrometheus · v5.0 · Autonomous epistemology

[![Discovery](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml/badge.svg)](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml)

**Which experiment could change my mind?**

Prometheus now keeps competing explanations, chooses measurements that
can separate them, and withdraws a law when it observes a counterexample.
It estimates reliability from earlier experiments before deciding what
to publish. A separate certification pass can check every remaining input.

## Run locally

From the repository root with Python 3.10+ and its standard library.

```sh
python3 experiments/language/inquiry_checks.py
python3 experiments/language/epistemology.py --certify --log inquiry.jsonl
```

Omit `--certify` for the fixed-budget comparison. The simulator still scores
all proposals offline. Each log record contains the starting measurements,
vocabulary and final tree. For v5, `trace` records input, answer and committee
size before each intervention. `withdrawn` identifies the first input
refuting the initial complete proposal. `published` records the scored
decision before optional certification. Look for an overturned proposal with

```sh
python3 - <<'PY'
import json
with open("inquiry.jsonl") as stream:
    trial = next(t for t in map(json.loads, stream)
                 if t["policy"] == "active" and t["withdrawn"] is not None)
print(trial["seed"], trial["first"], trial["withdrawn"], trial["tree"])
PY
```

## How trust is earned

* The [observer](experiments/language/inquiry.py) receives 64 observed pairs
  and a source vocabulary learned from 160 separate readings. It runs in a
  separate interpreter with the v4 lexicon. It sees neither the seed nor
  the instrument family. Each subsequent intervention returns one bit.
* It searches for two successive three-input concepts and a four-input
  output table. Candidates with equivalent predictions and equivalent
  unknown context partitions share a vote at construction. The search
  is restricted to v4's inferred or inherited concepts.
* For 16 probes, active sampling prefers the most even split of votes,
  breaking ties by the number of opposing known votes. Unknowns split
  evenly. A lone candidate prioritizes missing entries. Without candidates
  the observer samples randomly. Evidence eliminates incompatible laws,
  including uses of inherited definitions. It rebuilds the committee at
  the midpoint and end. Rejecting a law does not invalidate every use of
  its ingredients.
* The [coordinator](experiments/language/epistemology.py) takes the first
  complete proposal and groups it by policy, consensus status and use of
  borrowed definitions. It estimates reliability as (exact + 1)/(submitted + 2)
  from exhaustively scored calibration worlds. These estimates are frozen
  for evaluation. The publication threshold of two thirds values a correct
  law at +1, a mistake at −2 and abstention at zero. This is a design choice.
* Certification checks unseen inputs in order until the first contradiction
  or exhaustion. The extra cost is charged separately. This guarantee applies
  only to deterministic instruments with these 256 possible inputs.

## Results

The campaign covers 1,152 trials across calibration seeds 20000–20063 and
holdout seeds 30000–30063. Each phase tests three policies on three families
per seed. The v4 baseline and random committee receive identical samples.
Active sampling shares the first 64 and chooses its own final 16. Screening
reuses existing proposals. Each holdout cell gives **exact / wrong / abstained**.

| Method | Related vocabulary | Nested law | Single exception |
| --- | ---: | ---: | ---: |
| v4 transfer | 42 / 6 / 16 | 41 / 5 / 18 | 0 / 37 / 27 |
| Random committee | 42 / 6 / 16 | 39 / 6 / 19 | 0 / 37 / 27 |
| Active committee | 61 / 0 / 3 | 48 / 3 / 13 | 0 / 46 / 18 |
| Random screened | 40 / 0 / 24 | 36 / 1 / 27 | 0 / 31 / 33 |
| Active screened | 60 / 0 / 4 | 47 / 3 / 14 | 0 / 46 / 18 |

Active probing refuted 22 initial laws on the holdout, including 15 using
borrowed concepts. It recovered 109 of 128 structured laws before screening.
On the exception family one randomly chosen output is flipped. Agreement
within the grammar proved unreliable there. Screening lost two exact active
discoveries and removed zero errors. Under the stated utility, unscreened
active scored 11 and screened active scored 9 across all three families.

With certification the active pipeline retained 107 exact laws and rejected
49 errors at a cost of 22,663 additional measurements. Random retained 76
and rejected 32 at a cost of 15,979. Neither learned the exceptional rules.
The finite exhaustive judge, shared generator and restricted grammar limit
what this study can establish about real-world discovery.

## Previous experiments

[Language invention](docs/language.md) · [Blind observer](docs/unknown.md) ·
[Open frontier](docs/frontier.md) · [Integrated observatory](docs/observatory.md)
