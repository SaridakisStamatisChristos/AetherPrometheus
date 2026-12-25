# AetherPrometheus · v0.2

[![Discovery](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml/badge.svg)](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml)

**What does a machine do when its best explanation fails?**

In [the first experiment](baseline.md), two worlds agreed at every point the
observer could reach. It predicted x + y in both. One prediction failed on 294 of
392 unseen inputs. In v0.2 the observer decides where to challenge its conclusion,
retains the evidence and can use a correction in a different world.

## Run the experiment

Use stable Rust and Cargo. The engine is CPU-only and has no external crates.
Python 3 is only needed for independent baseline checks.

```sh
cargo test --release --offline --locked
cargo run --release --offline --locked -- lab.memory
cargo run --release --offline --locked -- lab.memory
```

The first invocation with a new filename starts cold. The second reconstructs
knowledge from disk before facing the same stream. Omit the filename for a
fresh in-memory run. Use a separate file for each independent experiment.
Run the original observer with `cargo run --release --example baseline`.

## How the observer changes its mind

1. **Find a base expression.** The [symbolic search](../src/lib.rs) distinguishes
   1,101 behaviors on the central square using minimax probes.
2. **Seek a contradiction.** The [scientist](../src/research.rs) compares the leading
   explanation with 144 possible corrections that are zero on that square.
   It chooses a point where the most competitors disagree with the leader.
   Ties favor a smaller worst-case survivor set, then the last point in grid order.
3. **Reconstruct.** A prediction error eliminates every inconsistent explanation.
   The experiment continues until one remains or the pool is empty. An empty
   pool means abstention. Inner-grid contradictions cannot be repaired by these
   outer-grid corrections.
4. **Expand the vocabulary.** A successful correction becomes a reusable feature.
   Initial features have form max(0, z − threshold) raised to power 1 or 2,
   with z drawn from x, −x, y, −y, abs(x), abs(y), thresholds 3–5 and
   multipliers ±1 or ±2. A promoted feature can be reused with a new base and
   a signed 32-bit integer coefficient. The agent divides the observed residual
   by the feature value and checks exact agreement with every previous trial
   in that episode. The feature family is human-designed.
5. **Track changing laws.** A tracker cycles through the 225 accessible points.
   A mismatch triggers a new investigation. It receives no world names or
   switch notices. An observable persistent change is encountered within one
   full sweep. Measurements must be stable during each investigation.
6. **Remember and recognize.** Previously accepted formulas take priority among
   candidates with the same base. Recognition requires a matching final theory.
   A familiar feature applied in a new formula counts as transfer.
7. **Measure knowledge.** Each episode reports distinct formulas and features,
   recall, probe count and withheld errors. Monitoring costs are separate.
   A larger archive alone does not establish improved prediction.

## Experimental protocol

The [runner](../src/main.rs) keeps the instrument fixed for 225 ticks per episode.
A discovery call can make several measurements within one tick. Only the evaluator
uses episode boundaries. Learning is confined to the integer square [−7,7]².
Each frozen theory is scored on the other 216 points of [−10,10]². Scores
never go back into the agent. Repeated worlds reuse the same test coordinates.
These are synthetic checks, not independent samples of real physics.

## Memory format

A versioned plain-text journal stores discovery probes as x, y, reading triples.
A period ends an investigation. Lines beginning with ! record changes.
Routine successful monitor checks are omitted. Each save writes a temporary file,
syncs it and renames it. Use one writer per journal. Loading repeats deterministic
probe selection and verifies the reconstructed journal. This checks structural
consistency, not authenticity. A restart restores knowledge and begins a new
stream, without resuming the previous monitor position.

## Verification

[Revision tests](../tests/revision.rs) cover the cold-versus-trained transfer control,
all 144 corrections on a fixed base, unseen coefficients, stable monitoring,
switches, recurrence and invalid journal records. The original exhaustive Rust
test and [independent Python oracle](../tests/oracle.py) remain in CI.

## Results · v0.2.0

[Reference run](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/runs/51765898133)

| Episode | Cold probes | Restart probes | Cold archive (theories, features) |
| --- | ---: | ---: | --- |
| Alias | 6 | 5 | 1, 1 |
| Drift | 6 | 5 | 2, 1 |
| Radius squared | 4 | 4 | 3, 1 |
| Transfer | 4 | 4 | 4, 1 |
| Asymmetric | 6 | 5 | 5, 2 |
| Alias again | 5 | 5 | 5, 2 |
| Radius squared again | 4 | 4 | 5, 2 |

Both runs detected all six switches and had zero errors in 1,512 withheld
predictions each. Recognition rose from 2/7 to 7/7. Discovery used 35 then
32 probes, an 8.6% reduction. Including 1,574 monitoring checks per run,
instrument calls fell from 1,609 to 1,606 (0.19%). Neither count includes
evaluation or the CPU cost of replay.

The first cold challenge at (7, 7) produced 18 instead of 14. After another
refutation and a distinguishing measurement, the observer retained
**x + y + max(0, abs(x) − 3)**. A fresh observer abstained on the transfer
world. With the new feature, a reading of 61 at (7, 7) gave residual 12
above xy. Dividing by the feature value 4 yielded coefficient 3.

The original 392-point test now overlaps the expanded probe region. Only the
216 points outside it remain withheld per episode. The two accuracy figures
therefore use different evaluation sets.
