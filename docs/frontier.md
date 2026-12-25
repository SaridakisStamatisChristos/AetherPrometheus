# AetherPrometheus · v2.0

[![Discovery](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml/badge.svg)](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml)

**What should a scientist investigate after the original questions run out?**

The v2 frontier starts from four response laws and recursively builds new
experiments from verified discoveries. There is no list of target equations,
last generation or fixed maximum degree. A growing archive and a queue of
unresolved questions determine what the observer encounters next.

## Run locally

From the repository root with Python 3.10+ and its standard library:

```sh
python3 experiments/frontier.py --live --rounds 128
```

Open [the observatory](http://127.0.0.1:8765). Inspect a claim for its
equation, instrument family, parent links, sensor count and novelty status.
The two curves separate successful verification from structural novelty.

```sh
python3 experiments/frontier.py --rounds 0
```

Zero means keep generating until Ctrl+C. Every completed experiment commits
to frontier.sqlite. Restart with the same seed and policy to continue.
The default CLI uses seed 42 and the economical policy. Use a new database
for a separate run, for example:

```sh
python3 experiments/frontier.py --seed 19 --policy random --rounds 512 --db control.sqlite
```

Use one writer per database. Stop the process before copying a database.
Archive size, integer arithmetic and restart costs grow with the run.
There is no background job after the process exits.

The v2 loop uses the v1 SQLite event graph and dashboard. Its generator,
solver and verifier run in Python. The previous nine-engine Rust/Python
observatory remains available as a separate reproducible benchmark through
[the v1 instructions](observatory.md). Its finite task bank does not
supply the new frontier. The two versions use separate database files.

## The research cycle

1. **Generate.** Begin with x, y, x+y and xy. Draw previously verified
   parents and construct a coupled, driven, mixed, cascaded, displaced,
   differenced or interaction response. The degree ceiling grows as three
   plus the bit length of the attempt number. The seven construction rules
   are supplied by humans. The space of possible compositions is unbounded.
2. **Choose.** The [agenda](../experiments/questions.py) considers up to twelve
   candidates. It can inspect the symbolic structure of the worlds it
   constructs. It favors unseen structures. The economical policy then
   rewards moves that produced new verified structures per sensor read,
   with an exploration bonus. The frontier policy targets a historical
   success rate near 65%. The random control samples one candidate.
3. **Infer.** The [observer](../experiments/discovery.py) receives a scalar
   sensor and published parent equations. It does not receive the move,
   its parameters or the target coefficients. It fits low-degree residuals
   around parent combinations and falls back to triangular Newton
   interpolation. Five additional checks use negative first coordinates.
4. **Verify.** The generator executes direct response operations and
   separately expands the reference polynomial. Every reading is checked
   against that expansion. Exact coefficient equality certifies an identity
   within the integer polynomial model. A failed fit remains unresolved.
   A submitted but unequal polynomial is rejected.
5. **Inherit.** The [coordinator](../experiments/frontier.py) publishes verified
   equations. Exact duplicates do not enlarge the parent pool. The frontier
   policy reopens the oldest outstanding question every fifth attempt,
   the economical policy every sixteenth. Retry interpolation capacity
   grows with age. The random control has no retry schedule.

The studies table retains target and proposed coefficients, parent IDs,
parameters, probe traces and retry lineage. Nonpositive parent IDs −3
through 0 denote the four seeds in the order above. The generator and
verifier know the target. Novelty is an explicit selection objective,
not a blind test of the scientist's ability to recognize novelty.

## Experiments

```sh
python3 experiments/frontier_checks.py
python3 experiments/frontier_campaign.py
python3 experiments/frontier_holdout.py
```

The first campaign uses eight seeds and 512 attempts per policy per seed.
Counts are summed across seeds after deduplication within each run. A
structure is the set of nonconstant exponent pairs, ignoring coefficients
and exchange of the two axes. This measures novelty relative to an archive,
not originality in the mathematical literature.

| Measure | Random | Frontier |
| --- | ---: | ---: |
| Attempts | 4,096 | 4,096 |
| Verified | 3,556 | 2,506 |
| Distinct new equations | 3,178 | 2,496 |
| New structures | 1,667 | 2,360 |
| Unresolved attempts | 540 | 1,590 |
| Sensor readings | 53,201 | 89,865 |
| New structures within 6,000 reads per seed | 1,528 | 1,394 |

The frontier solved 669 reopened questions. Without inherited equations,
replaying those same frontier tasks at the same interpolation limits found
1,144 structures. That control uses the recorded agenda, not a separately
evolving population. Sensor counts exclude generation, expansion and
verification. Repeated attempts can refer to the same unresolved question.

### Fresh-seed comparison at fixed sensor cost

After the first run exposed the cost of retries, the economical policy
was evaluated on eight different seeds. Each run counts the last complete
prefix within 6,000 readings. The boundary-crossing study is excluded.

| Policy | Counted readings | Attempts | New structures | Normalized cores |
| --- | ---: | ---: | ---: | ---: |
| Random | 47,971 | 3,713 | 1,510 | 1,503 |
| Frontier | 47,893 | 2,249 | 1,376 | 1,365 |
| Economical | 47,936 | 3,607 | 3,355 | 3,348 |

The stricter core count also removes a common monomial factor from the
nonconstant terms. The economical policy beat random on each of the
eight seeds. It favored two moves: drive and cascade accounted for
2,604 of its 3,355 new structures. Of the 3,607 attempts, 252 went
unresolved. No incorrect submission passed the exact verifier.

The result supports sustained generation over the tested horizon.
It does not establish indefinite progress or the ability to discover laws
outside this construction language. Cost-aware scheduling and reduced
retry frequency changed together, so their individual effects remain
unresolved. The stricter core metric was added after inspecting the
initial comparison.
