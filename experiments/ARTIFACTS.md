# The museum of tools

Can an invention survive outside its maker and become useful to a
different family? The v36 experiment adds persistent objects to the
v35 ecology. A stricter control restricts all inherited personal
routers to direct wires while permitting circuits inside objects.

## A tool that crossed founding families

In the direct-wire world with seed 261000, individual 74 from founder
14 manufactured tool 22 on patch 84 at time 67.98. Its maker died at
86.60. At time 9,104.82, individual 23,860 from founder 5 revised
that object into tool 651. Its score rose from 8 to 14 successful
choices over the 15 nonempty neighborhood configurations. The maker
died at 9,154.71. The revision was used 324 times, 318 after that death.

The [v35 enumeration](INVENTION.md) bounds every direct router at
12. The ceiling applies only to the routing interface. Other inherited
controllers still affect movement, diet, construction and interactions.
The external circuit therefore performs a routing function unavailable
to any personal router in this control.

Of 6,912 objects remaining across 48 direct-wire worlds at time 16,384,
25 in 16 worlds exceeded the ceiling. The featured tool was observed
during the run. Objects can later be overwritten. These examples were
selected after testing and illustrate possibility rather than frequency.

## Successive changes and their limits

In durable world 261000, three different makers on patch 20 produced
tools 510, 590 and 613 with scores 4, 8 and 10. All were from founder
37. Tool 613 saw 281 uses by other organisms. Its score remains
below the direct-wire ceiling. This tests successive improvement
separately from crossing a capability threshold.

A chain step requires an external primary source, a different maker
from that source, and a strictly higher score than every input.
A qualifying revision extends the primary source's chain. Any
nonqualifying publication resets it. Two successive steps qualify
as cumulative. Scores are computed for measurement only. They never
control action, reproduction, editing or survival.

| Across 48 durable runs at time 16,384 | Count |
|---|---:|
| Tools manufactured | 326,423 |
| Copies taken | 1,011,842 |
| Revision operations | 153,885 |
| Two-source combinations | 13,756 |
| Publications reaching at least two improvement steps | 903 |
| Uses of those publications by other individuals | 57,080 |
| Total tool uses | 26,125,625 |
| Uses after maker death | 23,516,988 |
| Uses by a different founding family | 451,154 |
| Uses following at least 32 idle time units | 327,368 |

Many revisions were ineffective. On the same input mask an object
selected a stocked patch when its user's personal circuit missed
1,990,930 times. The opposite occurred 2,714,780 times. A use means
an attempted draw, including misses. A rediscovery means use after
inactivity by the same physical instance. It does not imply awareness.
The experiment establishes external persistence, reuse and occasional
improvement. It cannot establish intentional design, teaching or
sustained technological progress.

## Mechanics

- Each patch can hold one manufactured object until replacement.
  Each organism has one portable slot. Copying leaves the original
  in place. Copies retain their maker and manufacturing date but
  start a new use history. Dropping discards a copy. Publishing
  places a copy or a personal design on the ground.
- An eight-entry inherited policy responds to the presence of a local
  tool, possession of a copy and success on the preceding draw. It
  selects personal use, local use, copying, portable use, publishing,
  revision, merging or dropping. The policy mutates with probability
  1/5 at birth. All newborns start empty-handed.
- During eligible food draws, construction commands get a 1/32
  opportunity to manufacture. Copying costs three ticks and production
  costs twelve. Revision uses the v35 editor on a carried, local or
  personal circuit, in that priority order. A merge imports one
  output of a different local tool into the carried design. It may
  leave behavior unchanged. The ordinary four-tick draw fee still
  applies. The local object is the fallback during most operations.
- Physical circuits use the same four sensors, two address bits and
  maximum of 48 gates as v35. Organisms can inherit personal routers
  through v35 mechanisms but no object directly writes into a genome.

## Controls and transfer

Seeds 261000–261023 and 262000–262023 form two panels. Modes 0–7
are durable, no objects, objects removed on maker death, exact
publishing only, no merging, no carrying, direct-wire personal routers,
and removal of every ground object and copy every 128 time units.
All run to 4,096. Durable and direct-wire continue to 16,384.

At 4,096 we transplant the ground objects of each extended condition
into a new population with seed increased by 10,000 and direct-wire
inheritance. All recipient state other than objects starts fresh.
Control branches start empty or with the same objects whose input
labels are swapped N/E and S/W. Object ages carry over. Recipients
can make and replace objects. Empty branches are shared comparisons
across the two donor types, not additional independent replicates.

At time 256, recipients of durable tools averaged 0.837 portions
per draw against 0.738 with swapped labels and 0.798 with empty
starting maps. Intact tools beat swapped ones in 21/24 worlds in
each panel. Against empty maps the counts were 13/24 in each panel.
The contrast with swapped tools can reflect harm from miswiring.
We did not find a consistent population advantage. Two-sided sign
tests exclude ties and are exploratory without multiplicity adjustment.

## Run locally

From the repository root with Bash, g++ (C++17), Python 3 and sha256sum

```bash
bash experiments/artifacts_suite.sh
g++ -std=c++17 -O3 experiments/artifacts.cpp -o /tmp/workshop
/tmp/workshop run 6 261000 4096 local.state
/tmp/workshop run 6 261000 16384 local.state
/tmp/workshop trace 6 261000 16384 > events.csv
/tmp/workshop view 6 261000 16384 128 > snapshots.csv
```

The run command resumes trusted local snapshots with checksums.
Trace and view replay from the seed. [The independent reader](artifacts_audit.py)
reconstructs both featured histories, including manufacture, parent
references, deaths, copies, drops, usage, inherited circuit behavior
and idle intervals. It checks logged transactions, not the entire
underlying movement simulation. [The package builder](artifacts_package.py)
evaluates all 16 masks for every final direct-wire world object.

Extract the **museum-of-tools** CI artifact and open museum.html
offline. Select either world, play its timeline, click a patch or
inspect a predecessor. The map shows sampled ground objects. Details
include uses over the full replay, including portable copies.
Artifacts.csv and heritage.csv follow [the report schema](artifacts_report.py).
The latter prefixes donor seed, donor mode and branch (0 empty,
1 intact, 2 swapped). External.csv uses seed, object ID, maker,
depth, signature, two output indices and NAND input pairs. Event
rows start with time in hundredths, event type and actor. B creates
an object, C copies, U uses, L discards and D marks death.
