# AetherPrometheus · v7.0 · Scientific evolution

[![Discovery](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml/badge.svg)](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml)

**When does a scientific vocabulary deserve to survive?**

Eight small languages compete to predict a sequence of binary instruments.
Each has room for three concepts. Their descendants inherit useful definitions,
induce new ones from measurements and fill spare slots through random mutation.
A language can disappear after repeated predictive losses.

## Reproduce the study

Run from the repository root with Python 3.10+ and its standard library.

```sh
python3 experiments/language/evolution_checks.py
python3 experiments/language/ecology.py --log main.jsonl
python3 experiments/language/lineage.py main.jsonl
python3 experiments/language/ecology.py --holdout --log holdout.jsonl
python3 experiments/language/lineage.py holdout.jsonl
```

The [campaign](experiments/language/ecology.py) prints environment, policy,
round count, exact recoveries, hidden accuracy (%) and replacements.
The [lineage audit](experiments/language/lineage.py) reconstructs the living
population and traces operator inheritance. Each log records the founders,
proposals, selected representative, retirements, parents, offspring and scores.
Seed, environment and step reproduce the inputs through `world()`.

## One generation

1. A separate [observer](experiments/language/evolution.py) receives 20
   measurements. Every language fits the best law it can express. The
   representative is chosen by historical validation performance before
   any new validation answers are revealed. All submissions are frozen.
2. The observer sees 32 new answers. The coordinator keeps the remaining
   204 inputs hidden for scoring. Exact recovery requires all 256 outputs.
3. Each language updates its accuracy estimate with weight 0.35 on the
   latest validation score. Its chosen word earns credit equal to accuracy
   minus 0.5. After three consecutive rounds more than five percentage
   points behind the round winner, a language becomes eligible for
   retirement. At most one retires per round, the lowest rated eligible one.
4. The two highest rated survivors each pass on their most credited word.
   The child can also induce a word from all 52 revealed examples by
   grouping residuals after removing one sensor and taking majority votes.
   Random distinct words fill remaining slots. Newborn scores start at 0.5.

A word maps three sorted sensor positions to one bit. A law combines that
bit with a fourth sensor by XOR and optionally reverses the output. The
109 available words depend on all three arguments and have zero in their
first entry, since output reversal covers complements. Each method shares
cached fits for the comparison. The universal baseline can use all words.
The experiment measures predictive differences, not runtime savings.

## Results

The main and replication campaigns each use eight seeds, 72 rounds per
environment and six methods. The streams share layouts and some initial
worlds, so these 20,736 scored submissions are paired observations.
Each cell shows exact laws out of 576, **main / replication**.

| Policy | Stable | Change and return | Fresh each round |
| --- | ---: | ---: | ---: |
| Frozen population | 51 / 76 | 54 / 61 | 13 / 12 |
| Random replacement | 132 / 143 | 82 / 107 | 13 / 12 |
| Inheritance and mutation | 143 / 199 | 106 / 100 | 11 / 14 |
| Induction and mutation | 220 / 238 | 164 / 186 | 16 / 12 |
| Full evolution | 350 / 378 | 225 / 240 | 8 / 11 |
| Universal search | 304 / 343 | 316 / 319 | 323 / 347 |

**Stable concepts rewarded specialization.** On replication seeds 80000–80007
the evolving population recovered 87, 139 and 152 exact laws over successive
24-round periods. Of its 378 exact laws, 216 used a word passed directly
from a parent. Universal search still achieved higher hidden accuracy
(91.24% versus 90.47%). A smaller vocabulary can break ties beneficially
even while making larger mistakes when it fails.

**Rapid change penalized specialization.** When a new pool replaced the
original for rounds 25–48, exact recoveries went from 87 to 69 and then
84 on its return. With fresh pools every round, evolution reached 66.73%
hidden accuracy against universal search at 92.38%. The three replication
streams recorded 847 retirements and lineages up to 11 generations deep.

The generator draws from a supplied grammar. What evolves is the selection
and transmission of operator definitions. The study does not demonstrate
open-ended syntax invention or a universal advantage for evolution.

## Earlier laboratories

[Paradigm change](docs/paradigms.md) · [Epistemology](docs/epistemology.md) ·
[Language invention](docs/language.md) · [Blind observer](docs/unknown.md) ·
[Open frontier](docs/frontier.md) · [Integrated observatory](docs/observatory.md)
