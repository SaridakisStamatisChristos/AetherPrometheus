# AetherPrometheus · v10.0 · Before science

[![Discovery](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml/badge.svg)](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml)

**Will a population pay to learn something when nobody rewards curiosity?**

The v10 runtime starts with 48 random programs. There are no assigned
researchers, publication rules, theories, training labels or research goals.
One of two resources is rich. A small draw always costs energy but can
reveal whether the chosen resource is rich. A large draw ends the turn.
Evolution determines whether agents combine these actions.

## Run locally

From the repository root with Python 3.10+ and its standard library.

```sh
python3 experiments/runtime.py --regime volatile --rounds 400
python3 experiments/runtime.py --regime volatile --inspect 100
python3 experiments/runtime.py --regime volatile --rounds 0
```

Output columns are day, living population, births and deaths including
displacements. The clock resumes from habitat.sqlite. Zero rounds means
continue until extinction or interruption. SQLite commits the program
population, public state and action traces together each day. Logs grow
with time. The habitat never repopulates after extinction.

Use a separate database for each seed, climate or turn budget. The default
budget of 48 allows every agent to act once. Lower budgets randomly ration
turns while charging everyone upkeep.

```sh
python3 experiments/runtime.py --regime seasonal --seed 19 --db seasons.sqlite --rounds 400
```

The [v9 unified laboratories](unified.md) remain available via
`--guided`. The legacy flags `--portable` and `--no-exchange` also select
guided mode. Each mode uses a separate database. The habitat uses the same
transactional clock format and bypasses all eight scientific engines.

## Rules and limits

Each [program](../experiments/emergence.py) has twelve instructions, a bit
register initialized to zero per turn, one persistent private bit and
access to one shared bit. Instructions can set or invert the register,
skip, load or store private memory, read or write the public mark,
draw from the resource selected by the register, or stop.

Daily upkeep costs three. Small draws cost three and return one on
success. The register receives the outcome except in the decoy control.
Large draws return twelve on success and zero otherwise. At 50 energy
an agent splits its energy with a mutated offspring. Zero energy kills
an agent. Random displacement limits the population to 48. Children
inherit code and start with empty memory. No behavior score affects births.

This environment supplies an informative action and a binary decision.
It can select for a short inherited reflex. It does not establish explicit
hypotheses, reasoning about evidence or the emergence of scientific institutions.

## Reproduce the campaigns

```sh
python3 experiments/emergence_checks.py
python3 experiments/emergence_campaign.py --log main.jsonl
python3 experiments/emergence_audit.py main.jsonl
python3 experiments/emergence_campaign.py --holdout --log holdout.jsonl
python3 experiments/emergence_audit.py holdout.jsonl
```

The [campaign](../experiments/emergence_campaign.py) runs 16 matched founder
seeds per climate for 400 days, then repeats on 16 fresh seeds. Main seeds
start at 110000 and replication seeds at 120000. Each final population is
frozen for 48 assay days without births or deaths, starting with blank
memory. Moving climates use new sequences. Fixed climates keep their
original resource. Reported rates average worlds equally, counting extinct
worlds as zero. The interventions are evaluation only.

| Climate | Surviving worlds | Turns with small draw | Energy lost when feedback scrambled |
| --- | ---: | ---: | ---: |
| Fixed | 16 / 16 | 2.8% / 4.9% | 0.05 / 0.02 |
| Daily random | 16 / 16 | 56.0% / 60.6% | 3.09 / 2.85 |
| Redrawn every eight days | 9 / 12 | 27.5% / 31.2% | 1.31 / 1.44 |
| Daily random with decoy feedback | 16 / 16 | 2.6% / 4.4% | 0 / 0 |

Pairs show main and replication, each out of 16 worlds. Energy effects
compare whole trajectories with the same starting population, order and
climate. The decoy already receives scrambled feedback. Its zero effect
is a consistency check. Silencing marks written by others reduced energy
in only 4 and 10 daily-random worlds, respectively. Evidence for useful
communication was mixed.

The [behavior audit](../experiments/emergence_audit.py) holds memory and
public state at zero and switches which resource is rich. Passing requires
making a small draw and then choosing the rich resource in both states.
In daily-random worlds 10 of 768 founders passed in each campaign.
After evolution, 370 of 768 and 375 of 762 living agents passed.
Among worlds with no passing founder, a passing descendant appeared
by the final census in 5 of 7 and 8 of 9 worlds. This diagnostic was
added after the first runs and is exploratory. Agents sharing ancestry
are correlated, so individuals are not independent replications.
