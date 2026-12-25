# AetherPrometheus · v4.0 · Inventing a scientific language

[![Discovery](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml/badge.svg)](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml)

**What if the measurements make sense only after inventing a new variable?**

Prometheus observes eight binary sensors and one outcome. Its original vocabulary
can express any table over four sensors. When this fails it searches for an
intermediate quantity, defines a symbol for it and tries again. A symbol can
take another symbol as an argument.

Here is a verified law from the first nested experiment, seed 0.

```text
T[1110101110010010](C150(C174(x0, x4, x5), x6, x7), x1, x2, x3)
```

C174 maps the eight possible input triples to the bits of 174, least significant
first. C150 combines that result with two more measurements. The final table
uses the resulting bit and three raw sensors. In every table the first argument
has weight one, the second two and so on. The three tables occupy 32 output
bits plus wiring, versus 256 output bits for an exhaustive raw table.

## Reproduce the experiments

Run with Python 3.10+ and its standard library from the repository root.

```sh
python3 experiments/language/checks.py
python3 experiments/language/campaign.py --log main.jsonl
python3 experiments/language/campaign.py --holdout --log replication.jsonl
```

Each JSON line records a trial's samples, available definitions, an example
conflict for the first four sensors when present, executable expression tree,
verdict and first failed input. Replay a law using the independent evaluator.

```sh
cd experiments/language
python3 - <<'PY'
import json
from campaign import predict, instrument
with open("../../main.jsonl") as stream:
    trial = next(t for t in map(json.loads, stream)
                 if t["family"] == "nested" and t["mode"] == "invent" and t["tree"])
print(trial["expression"])
print([predict(trial["tree"], x) for x in range(256)] ==
      instrument(trial["seed"], trial["family"]))
PY
```

## How definitions emerge

1. The [coordinator](experiments/language/campaign.py) sends observed pairs,
   mode and any prior definitions through the v3 process boundary. The learner
   receives no family, seed, hidden tables or verdicts.
2. The [learner](experiments/language/lexicon.py) tests every subset of up
   to four terms, requiring consistent observations and complete coverage.
3. For each triple it builds a graph on the eight local patterns. Two patterns
   must have opposite labels if they give different answers in the same
   surrounding context. A connected bipartite graph fixes a binary partition
   up to swapping labels. The all-zero pattern anchors label zero.
4. Prometheus substitutes the resulting operator for the triple and recursively
   searches the smaller vocabulary. It favors compression and backtracks on
   failure. When the partition is ambiguous it can try earlier definitions
   under argument permutations. Every substitution must fit all observations.
5. The judge evaluates the submitted expression on all 256 inputs. A single
   mismatch is a wrong submission. An incomplete search is an abstention.

## Results across 1,536 trials

Each cell gives **exact / wrong / abstained** across 64 worlds. Main seeds
were 0–63 and replication seeds 10000–10063. Each method sees identical
samples for a given world. Sampling is uniform without replacement.

| World and method | Observations | Main | Replication |
| --- | ---: | ---: | ---: |
| Two parallel concepts, fixed | 160 | 0 / 0 / 64 | 0 / 0 / 64 |
| Two parallel concepts, invention | 160 | 59 / 1 / 4 | 60 / 0 / 4 |
| Nested concepts, fixed | 160 | 0 / 0 / 64 | 0 / 0 / 64 |
| Nested concepts, invention | 160 | 56 / 0 / 8 | 58 / 0 / 6 |
| Transfer, fixed | 64 | 0 / 0 / 64 | 0 / 1 / 63 |
| Transfer, invention alone | 64 | 31 / 2 / 31 | 22 / 4 / 38 |
| Transfer, unrelated vocabulary | 64 | 32 / 7 / 25 | 22 / 7 / 35 |
| Transfer, related vocabulary | 64 | 39 / 8 / 17 | 30 / 6 / 28 |
| Simple, each of fixed and invention | 160 | 64 / 0 / 0 | 64 / 0 / 0 |
| Random table, each of fixed and invention | 160 | 0 / 0 / 64 | 0 / 0 / 64 |

Transfer worlds reuse the source's two hidden operations with shuffled
sensors and a newly drawn outer law. The related library comes from the
source submission regardless of verdict. The unrelated library comes from
the previous seed or an independent bootstrap if empty. Prior learning
costs 160 extra source observations. The related library supplied at least
one otherwise unresolved definition in 19 exact main trials and 13 exact
replication trials. It improved exact recovery while increasing wrong
submissions relative to invention alone.

**Limits.** The grammar supplies binary values, ternary operators and a
four-input root. The learner invents operator semantics and compositions
within those constraints. The structured worlds were designed to admit
such decompositions. Exact recovery means functional equivalence and does
not establish that the internal concepts are unique or physically causal.
The experiment uses static measurements and a fixed sampling schedule.

## Earlier laboratories

The [v3 blind observer](docs/unknown.md), [v2 open frontier](docs/frontier.md)
and [v1 integrated observatory](docs/observatory.md) remain available and run
in CI. Use v3 for interactive ring interventions and the live dashboard.
