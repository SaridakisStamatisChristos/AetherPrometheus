# AetherPrometheus 40.0 · Can an organism predict before it acts?

[Results](thought_results.txt) · [Event replay](thought_audit.txt) · [Simulator](thought.cpp) · [Previous world](LEXICON.md)

**The first model lost to persistence in all 48 worlds.** Averaged equally
over worlds, its eight-bit predictions were 1.29 percentage points less
accurate than repeating the previous observation. A follow-up model that
learned when to trust each predicted bit beat persistence in 41 of 48
worlds, by 0.36 points on average. This modest effect is worth separating
from the much larger number of times a forecast changes a decision.

## Ten capabilities and their boundaries

The continuous world, reproduction, stores, institutions and v39 communication
remain active. No points, energy or offspring are awarded for prediction,
novelty, messages or planning. The new computations are free. The local
vocabulary and model are bounded, and the simulator provides sensors,
learning algorithms, external memory, and the comparisons below.

1. **Internal representations.** An observation records food A and B at
   least four, wear at least four, company, a store, stocked goods, a
   public post and a tool. Every organism starts without prototypes.
2. **Category formation.** A new observation outside an inherited Hamming
   radius creates a prototype unless eight already exist. Reuse picks the
   closest, breaking ties by creation order. The categories depend on
   individual experience. The primitive sensory dimensions are supplied.
3. **Variable sequences.** An organism may demonstrate active features
   on a patch board. Local symbol indices are assigned by random starting
   slot and probing. A writer can encode its previous scene using up to
   eight symbols. Unknown parts can be lost. Empty sequences are skipped.
4. **Composition.** The original board also names conjunctions recurring
   across consecutive observations. It greedily covers the scene with
   disjoint signs, interpreted by union. Operator variants evolve masks
   selecting union, intersection, subtraction or replacement by symbol
   class. The later pair variant induces ordered production rules locally
   after three occurrences. A new pair may use earlier pairs, making a
   small recursive vocabulary. Rule induction and expansion are supplied.
   The actual productions depend on experience. This tests compression
   and compositional reference, without establishing natural syntax.
5. **Displaced reference.** After moving, a writer can leave a record about
   the patch it just left. A later reader knows the direction and can use
   the decoded scene to consider moving there. The recorded truth is used
   only for scoring. The message describes a past observation and may be
   stale. The site pointer and the public symbol definitions are supplied.
6. **Counterfactual rehearsal.** Each prototype has separate forecasts
   for proposing no movement or proposing movement. Both are evaluated
   before choosing. The existing body can veto movement. Predictions
   concern proposals, and only the executed proposal gets evidence.
   Accuracy for the unchosen branch is unobserved.
7. **Internal review.** Each candidate successor is fed back into the
   model to compare its two possible continuations. The second pass
   weighs half as much as the first against an inherited target pattern.
   A decoded message can alter the movement score and direction. An
   inherited gate allows the resulting proposal to replace the ordinary
   controller. This is a private computational loop, with no evidence of
   conscious or verbal inner speech.
8. **Hypotheses and revision.** The next observation updates the selected
   category and proposal's per-bit majority. Ties retain the current
   estimate. The critic keeps a bounded history of raw model wins over
   persistence per bit, using the model only when its balance is positive.
   Updates precede the next forecast and never use its future outcome.
9. **Collective memory.** A board carries 16 definitions contributed by
   different writers, plus one message available for 32 units or until
   replaced. Definitions persist after the authors die. Children inherit
   dispositions and targets with mutation, starting with empty forecasts.
10. **Representation systems.** Operators and site-specific inventories
    vary. The pair variants reserve eight slots for terminals and eight
    for productions. An ordered pair is collapsed into a fresh sign with
    a stored expansion and cached meaning. This prevents early complex
    signs from consuming all slots for basic features.

## Experimental design

Two panels of 24 seeds start at 301000 and 302000. Each arm runs to 4,096.
The initial full arm continues to 16,384. Every one of those 48 long worlds
survived. Modes 8–13 are exploratory follow-ups using the same seeds after
observing deficiencies in the initial model. They need fresh replication.

| Mode | Treatment |
|---|---|
| 0 | Initial model, recurrent conjunctions, two-step review |
| 1 | Original v39 trajectory with state equivalence check |
| 2 | Persistence predictions and baseline commands |
| 3 | One-step model |
| 4 | No boards |
| 5 | Read each sign one slot out of alignment |
| 6 | Atomic signs only |
| 7 | Observe and predict with baseline commands |
| 8 | Per-bit critic |
| 9 | Inherited composition operators |
| 10 | Operators plus critic |
| 11 | One-step critic |
| 12 | Ordered pair induction with reserved terminals |
| 13 | Integrated pair induction and critic |

At 2,048 four forks per seed retain the initial model, erase boards, swap
the stay and move hypotheses, or rotate board definitions under existing
messages. The control must reproduce the uninterrupted census at all
overlapping times. Measurements cover 672 trajectories and 192 branches.
The paired sign tests use whole worlds, omit ties and are exploratory
without adjustment for multiple tests. Follow-up gains are relative to
persistence on each model's own trajectory. Different proposals change
future observations. A better forecast does not imply a fitness benefit.

## What was observed

Through 4,096 the initial model tested 14,465,614 forecasts and changed
1,532,297 commands relative to the upstream proposal. Two-step review
alone changed 15,140 commands before message effects. The critic's
two-step variant had no consistent prediction advantage over one step.

The initial board reconstructed 5,690,960 of 10,497,246 reads exactly
(54.21%). Shifting the same symbol indices by one on those same reads
yielded only 25,661 exact matches. The ordinary atom-only boards achieved
90.31% pooled exactness. This exposed the original board capacity problem.

The ordered pair variant kept exactly the same number of reads and exact
matches as atomic signs at every sampled time in all 48 seeds. It used
2.48 symbols per read instead of 3.66, a 32.4% reduction in transmitted
symbols, excluding board storage. The integrated version reconstructed
89.15% of reads and beat persistence in 40 of 48 worlds by an average
of 0.29 percentage points over all 48.

In seed 301000 the independent event audit replayed all 306,312 evaluated
forecasts, checked both branches against earlier observations and matched
messages to the writer's earlier scene. Of 2,381 first observed multi-sign
sequences on a board whose components had all been read before on that
board, 1,597 reconstructed the entire scene. The shared decoder itself
makes recombination possible. In 11,043 reads the writer died before the
reader's birth. Such readings can repeat the same message.

## Reproduction and data

Run from the root with Bash, g++ supporting C++17, GNU coreutils and Python 3.10+.

```sh
bash experiments/thought_suite.sh
python3 experiments/thought_browser.py  # requires google-chrome
g++ -std=c++17 -O3 experiments/thought.cpp -o thought
./thought run 13 301000 2048 world.save
./thought run 13 301000 4096 world.save
./thought trace 0 301000 4096 ledger40.csv > thoughts40.csv 2> census40.csv
```

Open thought-atlas.html offline from the **thought-atlas** Actions artifact.
The trajectory selector covers all arms and forks. The separate board
inspector always shows the last observed read per site in the focal trace.

CSV census columns are seed, mode, time, living, births, moves, trades,
shared withdrawals, decisions, forecasts tested, persistence bit errors,
forecast bit errors, exact forecasts, hypotheses started, revisions, new
categories, reused categories, nonidentical reuse, signs, compound signs,
writes, reads, multi-sign reads, exact reads, exact shifted reads, dead
writer reads, external sign use, dead sign inventor reads, compound reads,
symbols read, divergent forecasts, review preference changes, message
preference changes, command changes, message command changes, review
command changes, move proposals, trained proposals, message command
changes without immediate overwrite, cumulative category counts.
Fork rows prepend intervention ID. Trace times are hundredths. P rows
record forecasts, R rows record references. See [audit](thought_audit.py)
for the full event decoder.
