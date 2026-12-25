# AetherPrometheus · v3.0 · The Unknown Universe

[![Discovery](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml/badge.svg)](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml)

**Can an observer reconstruct the rules of a world it can only touch through measurements?**

Give Prometheus a ring of 17 cells. Each cell has three possible colors.
The observer sets the entire ring, advances time by one tick and reads the
result. It chooses the next experiment. Eventually it must submit a complete
rule, report missing evidence or concede that its assumptions failed.

## Watch a discovery

Run from the repository root with Python 3.10+ and its standard library.

```sh
python3 experiments/unknown/lab.py --live --rounds 20
```

Open [the observatory](http://127.0.0.1:8765). Select a claim to inspect
the offsets, rule table and prediction result. Stop with Ctrl+C. Restart
with the same settings to continue from the last committed trial.
Use `--rounds 0` for continuous experiments. Each world gets a fresh learner
state. Use a separate database when changing seed, budget or policy.

```sh
python3 experiments/unknown/lab.py --mode active --budget 8 --seed 97 --db paired.sqlite
python3 experiments/unknown/checks.py
python3 experiments/unknown/campaign.py
```

In `unknown.sqlite`, join `events` and `trials` on `id`. Each trial saves
the ordered pairs of interventions and readings, the submission and the
rollout verdict (NULL for abstentions). Reconstruct the simulator with the
configured seed and zero-based trial index.

## What the observer knows

The [broker](experiments/unknown/blind.py) starts a separate isolated Python
interpreter with a copy of [observer.py](experiments/unknown/observer.py)
in a temporary directory. It sends dimensions, budget and policy, followed
only by readings. The seed, simulator, family, exact verdict and rollout
stay with the coordinator. These precautions guard against accidental
information leakage. They do not sandbox hostile code.

The observer assumes a deterministic stationary rule shared by all cells,
depending on at most four relative positions. It searches all 17 positions
in increasing order of model arity, rejecting any projection that gives
conflicting answers for the same context. It takes the first consistent
projection and abstains if any entry is missing. For complete rules it
also searches for equations by substituting two variables into the table
and comparing all nine assignments.

The [simulator](experiments/unknown/universe.py) draws offsets within three
cells and generates five kinds of worlds. Conditional transport, ordered
competition and composed random tables exercise common patterns. A rare
trigger changes one of 81 contexts. A fifth family breaks spatial symmetry
at one site, deliberately violating the observer's assumptions.

## How to tell when a prediction is lucky

After submission the judge compares both rules on every assignment to
the union of their coordinates. This establishes equivalence on rings of
size 17 and above for these uniform local systems. The defective site
precludes a uniform rule. Separately, a model must predict 64 ticks on a
fresh 41-cell ring, feeding back its own predictions. A successful rollout
alone can miss a rare exception.

## Campaign results

Eight seeds × 20 worlds × two budgets × three policies. Each row uses the
same 160 worlds, including 32 defective ones. One reading returns 17 colors.
The policies share a fixed observer random seed. Budgets equalize readings,
while computation varies.

| Readings | Policy | Exact | Wrong | Incomplete | Contradicted | Wrong but passed rollout |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 8 | Random | 81 | 14 | 33 | 32 | 4 |
| 8 | Paired | 20 | 18 | 93 | 29 | 5 |
| 8 | Coverage | 96 | 17 | 15 | 32 | 4 |
| 32 | Random | 124 | 1 | 3 | 32 | 0 |
| 32 | Paired | 127 | 1 | 0 | 32 | 0 |
| 32 | Coverage | 128 | 0 | 0 | 32 | 0 |

Random draws a fresh ring every time. Paired (`active`) spends the first
eight probes on four single-cell perturbation pairs to identify causal
offsets. Coverage begins with three random rings. After initialization
both adaptive policies choose among 32 candidate rings to maximize new
contexts while the tentative table has gaps.

Coverage was added after examining the other two policies on these seeds.
Its perfect separation at 32 readings is exploratory. The benchmark tests
a restricted class of synthetic laws and cannot establish general scientific
discovery. The search cost grows rapidly with the number of possible inputs.

### Fresh-seed replication

After fixing all three strategies, I repeated the 32-reading comparison
on seeds 1301 through 1308. Of 128 uniform worlds, random recovered 123,
paired recovered 127 and coverage recovered 128. All three abstained
on all 32 defective worlds. This tests new instances of the same families.
The observer random seed remained fixed.

```sh
python3 experiments/unknown/campaign.py --holdout
```

## Earlier laboratories

The [v2 open-ended frontier](docs/frontier.md) still generates questions
from verified discoveries. The [v1 observatory](docs/observatory.md) runs
the integrated historical engines. Both remain in the Discovery workflow
alongside the blind experiment.
