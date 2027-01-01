# Invention by composition

A claim of invention needs a baseline. This experiment asks whether
a descendant can inherit a useful input–output function outside the
entire starting class, including starting designs never sampled.
The claim applies to a new food-transfer interface. Older controllers
still govern movement, social encounters and construction.

## What evolved

All organisms start with two wires connected to any of four sensors
or two constants. Each sensor reads whether the neighboring patch in
that direction holds any of the focal food. Organisms with affinity
at least two use A, the others use B. The two output bits select
north, east, south or west in that order. When local stock is below
four and the strongest cell can pay four ticks, the apparatus draws
up to three portions from the selected neighbor. It moves existing
food immediately before ordinary feeding. It pays even on a miss.

Reproduction can insert a NAND gate on an existing edge, reroute
an edge, delete a gate or import the reachable subgraph of a neighbor's
output. A donor must share the parent's patch. There is no global
archive available to organisms. Gate inputs refer only to earlier
terminals, so evaluation always terminates. The circuit has a 48-gate
limit. The heritable v34 mutation rate sets the probability of an
edit attempt. Food availability, expenditure and encounters continue
to affect survival through the v32–34 ecology. No reward depends on
circuit size, novelty, test score or passing a threshold.

The seven arms in order allow composition, restrict to wires, remove
horizontal imports, disconnect the apparatus, substitute random masks,
limit to one gate and limit to two gates. Disconnecting also removes
the operating cost. Random masks preserve the physical effect of
drawing from the addressed patch.

## Evidence

The [independent evaluator](invention_report.py) enumerates unordered
pairs of NAND inputs, including repeated inputs, and all ordered output
pairs. It includes constants, unused gates and shared intermediate
results. It tests all 16 input masks. The empty mask contributes to
functional identity but offers nothing to select.

| Maximum gates | Distinct functions | Best choices out of 15 |
|---:|---:|---:|
| 0 | 36 | 12 |
| 1 | 166 | 13 |
| 2 | 730 | 14 |
| Evolved example | One observed function | 15 |

The first 48 seeds form two panels of 24. All arms ran through time
4,096 and the full arm continued to 16,384. At 4,096 the full arm
beat wire-only mean scores in 45 of 48 paired worlds. Removing imports
had no clear replicated effect. The emergence of a perfect circuit
was rare. In seed 251023 there were 20 perfect carriers at 4,096 and
none at 16,384. Seed 251010 had ten at 16,384. These are sampled
censuses and cannot exclude transient discoveries elsewhere.

At the final census, 1,844 of 3,975 circuits exceeded the wire ceiling.
The independent Python interpreter rebuilds every circuit and checks
all outputs against the compiled simulation. Among perfect survivors
we selected the shortest stored genome, breaking ties lexicographically
by record. Selection is retrospective.

In world 251010 the first perfect birth was individual 50440 at
time 16,135.26. Its immediate parent scored 14. Descendants retained
the same function along a path of seven births. The selected carrier
50924 had 47 gates. The [simplifier](invention_package.py) merges
identical Boolean signals and removes unreachable gates, producing
11 gates. Exhaustive equivalence includes the empty mask. This is
a simplification, with no claim of minimality.

## Transfer

The [transfer runner](invention_state.hpp) restores populations after
16,384 time units. It clears structures and signal traces and replaces
food, wear and future rain. One condition uses diffuse stocks of zero
through six portions. The other supplies 32 portions with probability
1/8 and otherwise zero. Bodies, positions, relationships, other terrain
state and developmental history carry over. Each branch runs 64 time
units, including births and deaths.

We compare 40 branches per condition and seed. Native control leaves
the population's circuits active. Other branches disable transfer,
feed random inputs, impose the selected circuit, or impose each of
36 direct wirings. Imposed functions govern all organisms including
offspring. This tests immediate portability, not long-term fixation.

The third panel, seeds 253000–253023, was excluded from discovery.
For each metric, each world's best direct wiring is chosen after
averaging the two conditions. The best fixed wiring instead uses
a single winner over the entire panel. Both favor the baseline.

| Held-out mean | Native | Selected | Best fixed direct |
|---|---:|---:|---:|
| Portions per attempt | 0.7582 | 0.8795 | 0.7581 |
| Final population | 80.90 | 82.56 | 83.83 |
| Births | 246.19 | 240.58 | 266.54 |

The selected design beat the per-world best direct wiring on portions
per attempt in 24/24 held-out worlds. Against native circuits it had
more living organisms in 14 worlds, fewer in nine and tied in one.
Births were lower in 18. Higher intake per attempt does not imply
improved fitness. The short trials, resource distribution and actuator
design limit extrapolation. Reported two-sided sign tests use whole
worlds, exclude ties and have no multiplicity correction.

## Run locally

From the repository root with Bash, g++ (C++17), Python 3 and sha256sum

```bash
bash experiments/invention_suite.sh
g++ -std=c++17 -O3 experiments/invention.cpp -o /tmp/invent
/tmp/invent run 0 251010 4096 local.state
/tmp/invent run 0 251010 16384 local.state
/tmp/invent lineage 0 251010 16384 > births.csv 2> final-circuits.csv
/tmp/invent view 0 251010 16384 128 > replay.jsonl
```

Run resumes a trusted local checkpoint and rejects mismatched modes,
seeds, backward time and checksum failures. Lineage and view replay
from the seed. Open circuit-lab.html to inspect the evolved logic and
observatory.html to replay the world. The observatory's network counts
refer to the underlying v34 recurrent networks. The circuit lab
displays the separate v35 routing circuit.

The CI artifact includes the following headerless files.

- invention.csv contains seed, mode, time, living, births, deaths,
  actions, attempts, portions moved, imports, changed functions and
  variable tuples of signature, living count and longest current
  inheritance streak separated by colons. A signature packs the
  direction for mask m in bits 2m and 2m+1.
- circuits.csv contains seed, individual, origin of current function,
  inheritance streak, signature, low output, high output and NAND
  input pairs. Terminals 0–3 are N/E/S/W and 4–5 are false/true.
- ancestry.csv contains time in hundredths, child, parent, donor or
  zero, signature, origin, inheritance streak and gate count.
- transplants.csv contains seed, climate, intervention, final living,
  births, actions, attempts, portions and gross energy ticks. Codes
  −4 through −1 are native, disabled, noise and selected. Direct
  wiring ID is six times the low terminal plus the high terminal.
- champion.txt stores low output, high output, gate count and input
  pairs. The trial command reads this format.
