# AetherPrometheus · v8.0 · A civilization of scientists

[![Discovery](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml/badge.svg)](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml)

**What survives when every scientist is replaced?**

Four simulated researchers work in two institutes. Each keeps a notebook,
conducts independent experiments, and proposes laws in the v7 language.
Collaborators can pool evidence. The other institute reviews their work.
After twelve rounds the scientist process exits. Four successors start
with empty notebooks. One experimental condition preserves a journal of
six operator definitions across those restarts.

## Reproduce the study

Run from the repository root using Python 3.10+ and its standard library.

```sh
python3 experiments/language/society_checks.py
python3 experiments/language/civilization8.py --log main.jsonl
python3 experiments/language/journal_audit.py main.jsonl
python3 experiments/language/civilization8.py --holdout --log holdout.jsonl
python3 experiments/language/journal_audit.py holdout.jsonl
```

The [campaign](experiments/language/civilization8.py) reports training
budget per person, environment, policy, rounds, exact laws, hidden accuracy
(%), accepted papers, false acceptances and exact selections citing an
earlier cohort. Each JSON line records a round including input assignments,
papers, review errors, journal contents and scores. The [audit](experiments/language/journal_audit.py)
reconstructs the journal, checks citations and compares preservation with reset.

## One research cycle

1. The coordinator randomly partitions 256 possible inputs into four
   disjoint pools. Each [scientist](experiments/language/society.py)
   independently samples 8 or 16 training inputs and reserves another 8
   for replication. All policies share these assignments. Only the
   coordinator has access to the simulator.
2. Each scientist maintains four private operators and can induce a new
   one from the current readings. Each pair can fit a joint law using both
   notebooks' current observations and vocabularies. Privacy is enforced
   by the experiment's data flow within a shared cohort process.
3. Papers are submitted before replication answers are revealed. Individuals
   receive eight self or external checks. Joint papers receive sixteen
   checks from two external reviewers. Lowest review error wins, with
   training error and submission order breaking ties.
4. Zero review errors are required for admission. A journal stores the six
   most recently accepted distinct operators, preferring them when training
   errors tie. It stores neither raw answers nor complete fitted laws.
5. The judge scores the selected paper even if reviewers reject it.
   Exact recovery requires all 256 outputs. Hidden accuracy uses the 192
   or 160 inputs unseen by all scientists.

## Results

Main seeds 90000–90007 and replication seeds 100000–100007 each run for
72 rounds per environment and training budget. The 6,912 round records
contain 34,560 paired policy outcomes. The streams share some worlds.
Each cell gives **main / replication** exact recoveries out of 576.

### Eight training observations per scientist

| Selection policy | Stable concepts | Change and return | Fresh concepts |
| --- | ---: | ---: | ---: |
| Individual, self review | 5 / 5 | 3 / 6 | 7 / 7 |
| Individual, external review | 5 / 6 | 4 / 7 | 7 / 6 |
| Joint, external review | 296 / 279 | 317 / 273 | 294 / 265 |
| Joint, journal erased at turnover | 432 / 400 | 455 / 396 | 286 / 271 |
| Joint, persistent journal | 526 / 490 | 514 / 467 | 280 / 265 |

On stable replication worlds, preserving the journal gained 95 exact
recoveries and lost five relative to erasing it. Of 117 selections citing
a previous cohort, 105 were exact. When concepts changed every round,
the same preservation policy gained nine and lost fifteen.

Peer review alone had little effect on individual recovery. In stable
replication worlds, external reviewers accepted 57 individual papers,
51 of which were wrong somewhere on the full domain. The persistent
journal condition accepted 506 joint papers, including 16 errors.
Pooling evidence and changing the number of proposals and reviewers
happen together in the joint condition. The journal comparison holds
all three factors fixed.

### Sixteen training observations per scientist

| Selection policy | Stable concepts | Change and return | Fresh concepts |
| --- | ---: | ---: | ---: |
| Individual, self review | 367 / 361 | 369 / 349 | 385 / 353 |
| Individual, external review | 351 / 361 | 357 / 341 | 384 / 362 |
| Joint, external review | 568 / 565 | 567 / 566 | 571 / 570 |
| Joint, journal erased at turnover | 572 / 572 | 571 / 573 | 571 / 571 |
| Joint, persistent journal | 575 / 574 | 575 / 574 | 570 / 571 |

With more observations, joint fits already approach the ceiling and the
archive adds little. These results concern a finite family of binary
instruments. Research roles, institutional rules and turnover schedules
are supplied by the experiment. Learned definitions and the content of
the journal depend on the evidence.

## Earlier laboratories

[Scientific evolution](docs/evolution.md) · [Paradigm change](docs/paradigms.md) ·
[Epistemology](docs/epistemology.md) · [Language invention](docs/language.md) ·
[Blind observer](docs/unknown.md) · [Open frontier](docs/frontier.md) ·
[Integrated observatory](docs/observatory.md)
