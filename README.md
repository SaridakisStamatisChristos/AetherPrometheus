# AetherPrometheus · v40.0 · [The emergence of thought](experiments/THOUGHT.md)

[![Discovery](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml/badge.svg)](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml)

[v39 meaning](experiments/LEXICON.md) · [v38 institutions](experiments/POLITY.md) · [v37 settlements](experiments/COMMONS.md)

## v36.0 · The museum of tools

A tool outlived its maker by over 9,000 time units. An organism from
a different founding family revised it, improving its score from 8/15
to 14/15. Its personal routing circuit could score at most 12/15.

[Evidence and reproduction](experiments/ARTIFACTS.md) · [Results](experiments/artifacts_results.txt)

Open museum.html in the **museum-of-tools** artifact from a successful
[Discovery run](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml)
and select Direct-wire inheritance to inspect the two makers.

## v35.0 · Invention by composition

**A descendant evolved a routing rule that no founder could express.**
Given four neighboring patches, it selected one containing food in all
15 nonempty patterns. The best starting circuit handles 12. Even two
added NAND gates can only reach 14. The simulator never scores these
patterns during reproduction.

[Interactive circuit](experiments/circuit-lab.html) · [Methods and reproduction](experiments/INVENTION.md) · [Results](experiments/invention_results.txt)

Download circuit-lab.html and open it locally to toggle inputs and
disable gates. The **invention-lab** artifact from a successful
[Discovery run](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml)
also contains the population observatory, ancestry, circuits and trials.

All 24 held-out worlds moved more food per attempt with the selected
circuit than with their best direct wiring, averaging two fresh terrain
conditions per world. Population size showed no reliable gain against
the resident circuits. The design solves a specific routing problem.
The sensors, physical actions and gate grammar remain human-designed.

## v34.0 · The open-ended evolution engine

**What happens when the machinery of inheritance can itself evolve?**
Across 48 worlds the mean controller grew from 6 to 14.27 nodes.
The mean inherited probability of attempting a controller mutation fell
from 25% to 16.18%. These changes occurred alongside substantial
turnover. They do not establish that larger networks were advantageous.
In particular, the mutation operator proposes twice as many insertions
as deletions when both are possible.

### Explore a world offline

Download the **frontier-observatory** artifact from a successful
[Discovery run](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml),
extract it and open observatory.html. The file embeds 129 snapshots
of seed 241000. Scrub or play the timeline, select food, construction,
signals, wear or network size, then inspect a patch. Open replay accepts
other JSONL histories. All rendering runs locally.

[Simulator](experiments/frontier.cpp) · [Results and paired comparisons](experiments/frontier_results.txt) · [Checkpoint format](experiments/frontier_state.hpp)

### What the extended campaign measured

| Across 48 full worlds at time 16,384 | Count |
|---|---:|
| Worlds still populated | 48 |
| Actions | 62,205,079 |
| Births | 2,680,288 |
| Insertions and deletions | 209,182 |
| Structural changes retained through ten descendant births | 18,732 |
| Actions whose output mask changed with incoming signals | 5,515,084 |
| Actions whose output mask changed with learned weights | 14,515,589 |
| Food conversions after the last builder died | 1,073,259 |

Signal and learning effects compare the current output against a
one-step recalculation with incoming signals or learned offsets removed.
Other state is held fixed. Multiple outputs can request the same movement
and some actions cannot be afforded. These measures show controller
sensitivity. They cannot establish language, useful learning or adaptation.

We also restored identical worlds at time 2,048 and changed one
mechanism per branch. No intervention showed a consistent population
advantage across both panels at the 5% sign-test threshold. The panels
are exploratory, with multiple comparisons and no multiplicity correction.

### How the ten capabilities fit together

1. **Variable genomes.** Each v33 organism inherits a second genome
   of 1–64 nodes. It can gain a new node, duplicate one, lose one or
   attempt a point edit. The mutation rate itself is heritable.
2. **Different architectures.** Every node reads a sensor and one
   prior node state, applies a signed weight and bias, and activates
   a motor bit. Insertion and deletion can rewire recurrent paths
   because source indices wrap at the current genome length.
3. **Evolving interfaces.** Receptors sample local conditions, nearby
   food gradients, the previous cellular vote and signals. Motor bits
   steer or stop the existing body, control vote polarity, broadcast
   or build. The lowest active direction takes priority.
4. **Construction.** Spending 12 ticks changes a patch's signed
   structure by one. Strength is capped at 12 in either direction
   and decays one step every eight time units. A structure can
   redirect one existing food portion per weather update.
5. **Communication.** Four local channels cost two ticks each to
   write. A message lasts four weather updates unless overwritten.
   Organisms cannot read their own most recent emission on a channel.
6. **Lifetime plasticity.** When source and receiver were both active,
   a change in reserves can adjust the connection in an inherited
   direction. Learned offsets saturate at ±4 and reset at birth.
7. **Ecological niches.** Building can change the local resource mix
   for specialist diets, including after the last builder dies.
   The two food types and conversion physics remain designed assumptions.
8. **Innovation tracking.** Each length change gets an ID linked to
   the prior ID. Retention counts ten births carrying that ID across
   the lineage, allowing point edits. It is neither ten serial generations
   nor evidence of fitness. The ledger records structural events.
9. **Restartable universes.** Local checkpoints preserve pending
   events, living genomes, learning, terrain, interactions, random
   streams and lineage counters. Runs save every 512 elapsed units
   and at the requested endpoint. Use trusted local files. The checksum
   detects accidental corruption. The CLI currently supports up to
   one million time units per history.
10. **Field observatory.** A self-contained replay shows sampled
    histories, ancestry, network sizes, learned offsets by count and
    mutation probabilities. Snapshots can miss short-lived events.

### Reproduce or extend

From the repository root with Bash, g++ (C++17), Python 3 and sha256sum:

```bash
bash experiments/frontier_suite.sh
g++ -std=c++17 -O3 experiments/frontier.cpp -o /tmp/universe
/tmp/universe run 0 241000 4096 world.state
/tmp/universe run 0 241000 32768 world.state
/tmp/universe view 0 241000 8192 32 > replay.jsonl
/tmp/universe ledger 0 241000 4096 > changes.csv
```

The run command resumes when the state file exists. View and ledger
replay deterministically from the seed. Ledger columns are time in
hundredths, structural ID, prior ID, parent, child, operation (0 new,
1 duplicate, 2 delete), and new length.

Modes 0–7 follow [report order](experiments/frontier_report.py).
The controls freeze length, remove learned weights, suppress reception,
disable structures, disconnect recurrent inputs, fix mutation probability
or suppress emission. All eight run to 4,096 for seeds 241000–241023
and 242000–242023. Full worlds continue to 16,384. The matched branches
use the same eight modes and the same saved starting state. We compare
seed-level mean populations over four observations per window. CI
checks all 5,760 records, exact restoration, structural ancestry,
controller responses, energy conservation and browser playback.

## v33.0 · The cost of living together

**When raids and defense costs stopped, populations grew larger in
44 of 48 paired histories.** Three were smaller and one tied. The
average difference was 8.28 living organisms across the four subsequent
censuses. The intervention removes both losses to conflict and the
cost of maintaining defenses. It cannot separate those effects.

![Specialist counts alternate while attack and defense approach their limits](experiments/relations.svg)

In 48 worlds followed to time 16,384, the two specialist diets traded
places as the dominant resource changed. Average attack strength rose
from 2.05 at the first census to 2.94 on a 0–3 scale. Average defense
rose from 1.43 to 2.82. The gap between attacking past opponents and
facing past attackers narrowed. The bounded traits leave little room
for further escalation. The experiment cannot establish an open-ended
arms race.

### Who helped whom?

During the first 4,096 time units, **407,976 distinct pairs** exchanged
at least one energy gift. Of those, 35,432 gave in both directions.
Of 5,648 pairs that exchanged food, 526 did so more than once, with
a maximum of seven exchanges. A separate event reader reconstructs
positions, parentage, and pair histories for all 48 community runs.
It checks each interaction against co-location and reconciles the totals
with the simulator. The observations do not establish intentional
reciprocity or stable symbiosis.

| Extended community runs | Total through time 16,384 |
|---|---:|
| Worlds still populated | 48 / 48 |
| Encounters | 30,020,170 |
| Gifts | 2,519,746 |
| Raids attempted | 16,164,377 |
| Raids blocked | 7,640,718 |
| Direct kills | 1,129,536 |
| Completed food exchanges | 16,063 |
| Steps using copied headings | 9,802,821 |

Close relatives accounted for 20.2% of encounters, 33.4% of marker
matches and 24.4% of gifts. Close means parent, child or sibling.
Inherited markers correlate with ancestry. Organisms cannot read
the family tree. These aggregate shares alone cannot distinguish
kin preference from local encounters and differences in reserves.

### Mechanics

The v32 event queue, developing bodies, local births and persistent
terrain run together. Each founder also receives an interaction policy.
At birth a one-in-five draw can change a marker bit, attack or defense
strength, a following rule, scavenging or one response. Reproductive
success still depends on reserves. There is no social score.

- **Encounters.** An organism samples one neighbor on its patch.
  An eight-entry inherited table uses marker equality, relative strongest
  cell reserves and whether the same partner was encountered last.
  Available responses are ignore, give, raid and offer. The last partner
  updates for both participants.
- **Movement.** Before moving, an organism can copy a co-located
  neighbor's last heading according to marker match. Its cellular
  vote still controls whether it steps. Copying can preserve an
  already identical direction. This measure does not imply flocking.
- **Energy and conflict.** A gift transfers 32 ticks. Maintaining
  defense costs up to three ticks per action. Raids cost 4–16 ticks
  and can transfer up to 32–128 ticks from one cell. Attack versus
  defense determines penetration probability. A fully drained body
  dies immediately and its queued action is skipped.
- **Exchange.** Both policies must offer. Each processes a different
  local food for its partner, paying eight ticks per participant.
  The patch loses both portions. The conversion rule makes completed
  exchanges immediately beneficial, while opportunity costs and future
  population effects remain open. No pair receives a bonus for trading.
- **Scavenging.** Half of residual energy at death enters a local
  store that decays each weather update. Scavengers can recover up to
  48 ticks per visit. Completely drained victims leave no reserves.
- **Succession.** The spatial bias of new food switches every 512
  time units. Existing stores, bodies and ancestry persist. Comparing
  current attack against the previous census's defense and vice versa
  uses all possible pairings of inherited strengths within each world.
  This calculation measures penetration probabilities, not fitness.

### Reproduce the campaign

[Results](experiments/relations_results.txt) · [Pair histories by seed](experiments/relations_pairs.txt) · [Simulator](experiments/relations.cpp) · [Audit](experiments/relations_audit.py)

Run from the root with Bash, g++ (C++17), Python 3 and sha256sum.

```bash
bash experiments/relations_suite.sh
g++ -std=c++17 -O3 experiments/relations.cpp -o /tmp/community
/tmp/community run 0 231000 16384
/tmp/community trace 0 231000 4096 > events.csv
```

The two panels use seeds 231000–231023 and 232000–232023. Each
world is a replicate. Modes 0–9 in report order are community, isolated,
peace, no gifts, no trade, no carrion, masked markers, no following,
stable food geography and frozen social inheritance. Isolation disables
direct social mechanisms while retaining resource competition and
crowding cues. Masking treats all markers as unequal. Freezing stops
social mutation while ordinary genome mutation continues.

All ten modes run from birth to 4,096. Nine additional branches replay
the community history through 2,048 and then change one condition.
The report checks agreement at the branch census and compares paired
mean population sizes at 2,560, 3,072, 3,584 and 4,096. The extended
community runs reproduce the same early history. Sign tests are
exploratory, two-sided, omit ties and have no multiplicity correction.

CI saves 7,536 census records in the community-censuses artifact.
The [report reader](experiments/relations_report.py) defines column
order. Quantities are cumulative except live state and the cross-time
assay. Energy uses 128 ticks per unit. Event rows contain time in
hundredths, type, actor, partner or parent, position and value.
B/D mark birth/death, M movement, G gift, R/X successful/blocked raid,
T exchange and S scavenging. Values give birth reserves, deposited
remains, movement direction or transaction amount as applicable.

## v32.0 · Overlapping lives

**All 48 open worlds sustained populations through time 32,768.**
The extended runs recorded 4,754,379 births and 4,752,758 deaths.
At the last census, all living organisms within each world traced back
to a single founder. Two different feeding strategies persisted inside
those surviving family trees.

![Population by feeding affinity in the first open world](experiments/lifetimes.svg)

Each bar counts the living population of seed 221000. In every open world
both exclusive diets each represented at least 10% of the population at
all 57 observations from time 4,096 through 32,768. These are snapshots.
A strategy could disappear and return between observations. Mutation can
recreate either diet. We have no evidence here of reproductive isolation.

### What keeps a population alive?

| Condition at time 4,096 | Worlds alive / 48 | Mean population including extinctions |
|---|---:|---:|
| Open | 48 | 94.4 |
| No reproduction | 0 | 0 |
| No mutation | 47 | 60.5 |
| Offspring placed uniformly | 48 | 96.4 |
| Balanced diet forced | 46 | 58.9 |
| Cell division disabled | 48 | 96.5 |
| Movement disabled | 0 | 0 |
| No food regrowth | 0 | 0 |

Open populations outnumbered their mutation-free counterparts in 47
of 48 paired worlds. Single-cell populations sustained similar numbers
to developing bodies. Neither multicellularity nor local placement
showed a clear population advantage. Population size is a census
measure, never a selection score.

### Seven changes to the simulation

1. **Overlapping lives.** A priority queue advances directly to the
   next action. Individuals wait 0.80–1.20 time units between actions
   on a hundredth-unit grid. Equal times resolve by ascending ID.
   Weather advances on whole units. Censuses have no effect on events.
2. **Reproduction.** After feeding and surviving, an inherited four-bit
   rule reads the body's vote and whether it ate. The strongest cell
   must hold 448–960 ticks according to a heritable threshold. It
   transfers 256 ticks to a new one-cell body and pays 64 in overhead.
3. **Aging and death.** Each cell pays an age-dependent cost in addition
   to v30 maintenance. A body dies when its cells are gone or an
   age-dependent mortality draw succeeds. Death removes its pending
   activity and consumes remaining reserves.
4. **Local descent.** Offspring start one cardinal step away on the
   wrapping v31 landscape. Each inherits its parent's genome with a
   one-in-five chance of a single locus change. There are no tournaments.
5. **Population dynamics.** Only the initial 64 founders receive free
   energy. Births and deaths determine population size. No replacement
   schedule, rescue, or population target operates after initialization.
6. **Ancestry.** Each birth records its parent, founding family, depth,
   time, location and genome in trace mode. A separate Python audit
   reconstructs the first world's four censuses from births and deaths.
7. **Resource niches.** Two foods grow preferentially in different
   regions. Visits wear down the ground. Earlier arrivals can deplete
   a patch before competitors act. Inherited affinity gives weights
   w and 4−w to the two foods. A body can take up to twice each weight
   in portions, each yielding eight times that weight in energy ticks.
   The combined meal rounds down to a multiple of 32 ticks. This
   deliberately favors concentrated diets on rich matching patches.
   Evolution determines their prevalence within this designed tradeoff.

### Reproduce the experiments

[Simulator](experiments/lifetimes.cpp) · [Results and paired tests](experiments/lifetimes_results.txt) · [Event audit](experiments/lifetimes_audit.py)

Run from the root with Bash, g++ (C++17), Python 3 and sha256sum.

```bash
bash experiments/lifetimes_suite.sh
g++ -std=c++17 -O3 experiments/lifetimes.cpp -o /tmp/life32
/tmp/life32 run 0 221000 32768
/tmp/life32 trace 0 221000 4096 > family.csv
python3 experiments/lifetimes_audit.py family.csv lifetimes.csv
```

Arms 0–7 follow table order. Seeds 221000–221023 and 222000–222023
form two panels. Sign tests use paired world sizes, exclude ties and
are exploratory without multiplicity adjustment. The same seeds share
founders and weather, while event streams diverge with population history.
The extended open runs replay those seeds from birth and check agreement
at both overlapping observations. They are continuations of the same
experimental histories, not extra replicates.

The suite regenerates 1,536 rows in lifetimes.csv and 3,072 in long32.csv.
CI saves both as the lifetime-censuses artifact. Columns in order are
seed, arm, elapsed hundredths, living, peak, births excluding founders,
deaths, mutated births, surviving founder families, maximum living depth,
maximum historical depth, oldest and youngest living ages, last action
time, actions, moves, crowded actions, stored energy, earned energy,
energy spent or lost, five living affinity counts (0–4), then cumulative
A and B portions for each affinity. All times use hundredths.
Trace rows start with time, B or D and individual ID. Deaths add the
last position. Births add parent, founder, depth, position, parent
position, affinity, threshold index, gate mask and four v30 genes.

## v31.0 · Inherited ground

**Movement paid for itself in all 48 worlds. The ground bore the cost.**
Descendants started each lifetime among depleted patches and worn terrain.
At generation 1,000 they typically moved on 29 of 32 days and shared a
patch with competitors on 11. Restoring the soil alone increased daily
net energy in every population, even with starting food held fixed.

![Food, wear and occupancy at four times in the first persistent world](experiments/landscape.svg)

The figure follows the first seed, 211000, in its generation 1,000
evaluation. Food bars saturate at 18 quarter units. Dots show survivors
after feeding. The terrain above is the cumulative result of a thousand
generations of visits, harvests and uneven recovery.

### What did the descendants inherit?

We copied the full population and landscape immediately before evaluation.
Each replay uses identical starting positions and rain. Only the indicated
initial condition or mechanism changes. Daily net energy is averaged over
all 64 starting organisms, including those that die.

| Generation 1,000 replay | Panel A | Panel B |
|---|---:|---:|
| Inherited world | 0.522 | 0.528 |
| Movement disabled, saving its cost | 0.122 | 0.115 |
| Wear cleared, food unchanged | 0.820 | 0.819 |
| Both wear and food reset | 1.179 | 1.175 |
| Internal contact signals muted | 0.523 | 0.530 |

The last four rows measure effects across interacting populations.
An intervention changes where others eat and what remains tomorrow.
Silencing contacts retains wiring costs and leaves the local field intact.
We found no consistent energy benefit from contact signals. In separate
evolution runs, single-cell populations beat developing ones in 36 of 48
worlds. At generation 120 the blind control averaged 0.520 energy per day
against 0.512 with sensors. A simple strategy of moving frequently could
explain the gains. These results do not establish intelligent navigation.

### The world

- Each generation begins with 64 new v30 bodies at random sites on a
  wrapping 12×12 grid. Body state and positions reset. Food and wear
  persist. Three-candidate tournaments within four breeding groups use
  final reserves alone. All groups share one physical landscape.
- The most energetic cell's former probe gene specifies rest or one of
  four directions and a vote polarity. The body processes two symbols,
  here and ahead. Each encodes food availability and the presence of
  another organism. The cellular vote decides whether to take the step.
  Movement consumes 12/128 energy when the driving cell can pay.
- Decisions use a common snapshot. Arrivals divide food equally up to
  four energy each. Integer remainders stay in place. Each visitor adds
  one wear up to 15. Encounters are competition for shared resources.
- Patches start at six energy and hold up to 16. Fertility alternates
  every eight days. Rain supplies a quarter or three quarters of an
  energy unit with probability (16 − wear)/16. Daily recovery removes
  one wear with probability 2, 6, 10 or 14 out of 16 by region.
  An initial uniform 1/16 recovery trial nearly saturated the terrain.
  We retained it as the slow control. The comparisons are exploratory.

### Reproduce the campaign

Run from the root with Bash, g++ (C++17), Python 3 and sha256sum.

```bash
bash experiments/landscape_suite.sh
g++ -std=c++17 -O3 experiments/landscape.cpp -o /tmp/world31
/tmp/world31 trace 0 211000 1000 > days.jsonl
python3 experiments/landscape_view.py days.jsonl > world.svg
```

[Results and paired sign tests](experiments/landscape_results.txt) ·
[Raw population data](experiments/landscape.csv) ·
[Simulator](experiments/landscape.cpp)

Seeds 211000–211023 and 212000–212023 form two panels. Each seed is one
replicate. Tests are two-sided, omit ties and have no multiplicity correction.
All eight arms run through generation 120. Persistent, reset, single-cell
and random reproduction continue to 1,000. The other arms disable movement,
prevent wear, mask sensory cues or use slow recovery. Evaluations use a
separate weather stream and never affect reproduction.

CSV columns in order are seed, arm (0–7 in report order), generation,
initial food, initial wear, net, moves, shared organism-days, distinct
visited sites, surviving cells, surviving bodies, contact activations,
harvest, costs and four replay nets (fresh, wear cleared, frozen, muted).
Food and harvest use quarter units. Costs and nets use 128 ticks per unit.
The report gives moves and shared days per starting body, food and wear
per patch, and effects as inherited net minus replay net. The trace emits
day, food, wear, positions (−1 for dead), demand and realized growth.
The figure audit checks the persistent arm's movement, food and wear
transitions against those records.

## v30.0 · The origins of a nervous system

**Selection improved energy collection, but solitary cells still won.**
Each body starts as one cell. Evolution can change where it grows,
which inputs its cells respond to and when neighbors exchange signals.
At generation 1,000 the average body had five surviving cells. Disabling
transmission through contacts changed the transfer scores of 2,721 of
3,072 genomes. The average effect was small and changed sign between
panels. We found no consistent advantage from those signals.

![One body developing over 32 days](experiments/morph_body.svg)

Read left to right after each meal. Color tracks current gene expression.
A line combines either direction of contact. The ring marks activity on
the final symbol and E is total stored energy. For visibility we picked
the most contact activations among full bodies with a cell death,
pruning and at least five surviving cells at generation 1,000. This
unusually active individual grew nine daughters, lost one cell and
ended with 48.23 energy. Its daily gain was below the population mean.

### Did a body pay for itself?

Each panel uses 24 separate four-island simulations with 64 agents each.
Net is daily energy gained in a fresh 32-day competitive season. Passes
count genomes earning strictly above five net energy per day in **every**
isolated test. Each test starts from one cell with two energy units and
runs 64 days. Two balanced symbol orders cross six mappings, including
two withheld from training. Scores never feed back into evolution.

| Generation 1,000 | Net A | Net B | Final cells A / B | Passes A / B |
|---|---:|---:|---:|---:|
| Developing | 3.043 | 2.943 | 4.90 / 5.10 | 0 / 0 |
| Division disabled | 3.162 | 3.126 | 1.00 / 0.99 | 6 / 0 |
| Random reproduction | 2.847 | 2.705 | 6.57 / 6.02 | 2 / 0 |

Developing populations beat neutral populations in 20/24 and 23/24
paired seeds. Solitary populations beat developing ones in 18/24 and
20/24. These comparisons include how competitors reshape food supplies.
To isolate signaling we also replayed identical genomes without contact
transmission while retaining link formation and its energy costs.
The full body's mean daily advantage was +0.0201 and −0.0083.
The [full tables](experiments/morph_results.txt) give exploratory
two-sided sign tests over paired seed means, excluding ties, without
multiple-testing adjustment. The 64 agents in a population are related.

### What can evolve?

- A genome has four expression states. Each carries receptor, firing,
  memory, division, switching, death, contact, direction, daughter,
  motor and probe rules. Every exposed cell receives the current symbol.
  No symbol has an assigned location. A paid probe initiated by the
  highest-energy cell broadcasts its result.
- Each symbol advances the 3×3 lattice synchronously. A decaying integer
  field spreads locally. Directed contacts carry the preceding spike.
  A majority vote selects a bank, with ties going left. These interfaces
  and the four-state limit are designed assumptions. Cell roles and
  connections can vary during life.
- Food enters at the chosen edge of the living body. Adjacent cells
  exchange one fifth of their energy difference, rounded toward zero.
  Daily updates rebuild incoming links from paired activity, charge
  maintenance, update memory and allow death, switching and division.
  A daughter shares the parent's remaining reserves after division costs.
  A body with no surviving cells stops foraging.
- The v28 ecology supplies migration, depletion, secondary food and
  shocks. Local tournaments compare only final reserves. Each offspring
  can inherit a segment from another local donor and mutate. Neither
  complexity nor transfer performance earns a bonus. A useful nervous
  system remains an open question.

### Reproduce v30

Run from the repository root with Bash, g++ (C++17), Python 3 and
sha256sum. The suite regenerates 1,008 snapshots across seeds 201000–201023
and 202000–202023. All nine designs run to 120 generations. Full, solitary
and neutral continue to 1,000. The suite checks the archive digest,
restarts, energy accounting, tables and figure. An independent Python
interpreter checks all 12 scores for one slot per snapshot and every
passing genome, covering 12,600 scores.

```bash
bash experiments/morph_suite.sh
g++ -std=c++17 -O3 experiments/morphogenesis.cpp -o /tmp/body30
/tmp/body30 run 0 201012 120 body.state > first.json
/tmp/body30 run 0 201012 1000 body.state > final.json
/tmp/body30 trace 0 201012 1000 10 > days.jsonl
python3 experiments/morph_view.py days.jsonl > body.svg
```

Designs 0–8 follow table order in the full results. The fixed-edge control
connects all existing neighbors on each daily update. Blind disables
route receptors and paid probes but retains meal feedback. The archive
`morph.jsonl` records four genes per agent followed by lifetime counters
and transfer scores. Counters are harvest, costs, net, births, deaths,
switches, contacts added and removed, receiving activations, absolute
energy transported and surviving cells. Raw energy uses 128 ticks per unit.
Report flow is cumulative in energy units. Transfer scores follow mapping
order 12, 3, 10, 5, 6, 9 for each recorded order.

## v29.0 · The evolution of development

**241 of 3,072 developmental controllers passed the v28 transfer
screen after 1,000 generations.** Blocking growth or hiding meal
feedback eliminated all 241 passes. But 149 random founders and
216 descendants of random reproduction passed too. The new architecture
makes the behavior accessible. The evidence for a reliable advantage
from selection is weak.

### One controller, two histories

![Alternating and grouped symbol histories for the same controller](experiments/development_trace.svg)

Both histories present each symbol 16 times under the same mapping
1010. With grouped symbols the controller grew four cells and got
60 meals. With alternating symbols it grew three and got 30. The
first four decisions in the alternating history all failed. The same
unoccupied sites kept sharing a single cell, so learning about one
symbol could change the response to another.

This example was selected after testing. Among developmental passers
at generation 1,000, we chose the best worst-case net energy across
eight fresh orders and all 16 binary mappings. We then tried each of
24 symbol permutations under all six balanced mappings, both cycling
the four symbols and grouping them in blocks of 16. The figure shows
the lowest-scoring sequence under each arrangement. This controller
passed 78/144 cycling cases and 144/144 grouped cases. Of the 241
original passers, 46 cleared every cycling case and 101 cleared every
grouped case.

[Day-by-day trace](experiments/development_trace.csv) · [Inherited edits](experiments/development_edits.csv)

### What grows

The simulator reuses v28's shared ecology, local competitors, migration,
seasonal scarcity, shocks, depletion and seed dispersal. A controller
starts each lifetime with one cell at site zero. Four potential sites
correspond to the four sensory symbols. **This correspondence is
provided by the architecture.** A new cell copies the founding cell's
current bit and type. Unoccupied sites use the founder until its
division rule fires. Cells persist for the 32-day lifetime.

Three inherited gene segments each specify seven fields. In order,
they are the signal, memory update, division, connection, type switch,
decay and pulse rules. A type selects which segment a cell expresses.
The first five fields are mutable truth tables. Their inputs are:

| Operation | Inputs or effect |
|---|---|
| Signal | Current bit, incoming route signal, neighbor bit and pulse reading |
| Memory update | Current bit, last local output, outlet choice and whether food arrived |
| Division | Founder's bit and incoming signal |
| Connection | Previous active site's last output and local output |
| Type switch | Updated bit and whether food arrived |

The founding type selects silence or one of eight pulses before seeing
the route. A pulse costs 0.25 energy. Its reading initializes the route
signal. Silence initializes it to zero. A visited cell can connect to
the previous distinct site when the two sites differ. An incoming
one-bit message resets the connection's age. A daily aging step removes
an edge after its age exceeds one plus the type's decay field. Cell
updates and cyclic type switches occur only after harvest and only for
visited cells. Types, cell state and links are never inherited.

A meal pays at most ten energy. Every live cell costs 2/128 energy
per day and every incoming edge costs 1/128. Selection uses harvested
energy minus pulses and maintenance. No transfer cases, growth targets,
intelligence scores or complexity bonuses influence reproduction.

### Evolution and controls

Each generation contains four local populations of 16. Each birth
samples three local candidates with replacement and copies the best
net energy earner. A random local donor supplies a random segment
with probability 1/4. With probability 0.7 one field is targeted for
a bit flip or redraw. The neutral control copies the first sampled
candidate regardless of payoff. Its remaining operators are identical.
This is a new controller and reproduction scheme, so comparisons to
v28 across versions cannot isolate the effect of growth.

Two panels use 24 independent seeds each. All nine designs are tested
at birth and after 120 generations. Four continue through 1,000.
The same initial genomes are used for each design within a seed.

| ID | Design | Difference from the developmental treatment |
|---|---|---|
| 0 | Develop | One founder and all developmental operations |
| 1 | Fixed | Four cells at birth, permanent ring, one type, mutable state |
| 2 | Single | No division |
| 3 | No contact | No incoming links |
| 4 | One type | No type switching |
| 5 | No meal | Meal feedback hidden during updates |
| 6 | Free | No maintenance during evolution, ordinary costs at test |
| 7 | Flexible | Four cells at birth, plastic links and types |
| 8 | Neutral | Random reproduction |

### Transfer and counterfactuals

As in v28, each mapping test starts from birth and gives 64 single-link
decisions with feedback. Four training mappings and two withheld ones
are each tried in two shuffled orders. A pass requires more than five
net energy per day on **every** test. Five is the free constant-choice
benchmark. Maintenance makes that threshold slightly harder here.

| Passes out of 1,536 per panel | Initial | Replication |
|---|---:|---:|
| Develop, random founders | 81 | 68 |
| Develop, generation 120 | 89 | 111 |
| Develop, generation 1,000 | 138 | 103 |
| Fixed, generation 1,000 | 136 | 119 |
| Flexible, generation 1,000 | 189 | 237 |
| Neutral, generation 1,000 | 122 | 94 |

At generation 1,000, development beat neutral reproduction on pass
counts in 12 of 24 initial seeds and 10 of 24 replication seeds.
The design starting with all four plastic cells had the most passes.
Mean developmental earnings on the two withheld mappings were 4.912
and 4.654. Passing individuals were a minority in both panels.

Keeping the same 241 developmental passers and changing one condition
at a time left 195 passes without incoming messages, 57 without type
switches and 147 without pruning. None passed without division or
without meal feedback. These interventions also change later activity
and maintenance. They establish dependence under these conditions,
not a universal requirement for developing controllers.

Among those 241, 131 passed eight additional orders on all balanced
mappings. Only 56 passed those orders across all 16 possible mappings.
Only one passed a separate challenge using all 64 three-link routes
in a single shuffled order under each balanced mapping. Success on
single symbols does not demonstrate general route composition.

[Full report](experiments/development_results.txt) · [Per-seed results](experiments/development_runs.csv)

In the CSV, ecology measures a fresh shared lifetime, withheld and
worst are mean test energy per day, and passes through reversal count
individuals. Follow-up counts are restricted to original passers.
Reversal measures the second half of a 64-day test with the mapping
complemented after day 32. Cells is the daily mean live count. Links,
cuts, switches and messages are lifetime counts per agent. Upkeep is
daily energy. The independent unit is the seed. The exploratory paired
sign tests omit ties and have no multiplicity correction.

### Reproduce, continue and trace

Use Bash, Python 3 and g++ with C++17 and UBSan.

```sh
bash experiments/development_suite.sh
g++ -std=c++17 -O3 experiments/development.cpp -o grow
./grow run 0 191005 500 organism.state > gen500.json
./grow run 0 191005 1000 organism.state > gen1000.json
./grow trace 0 191005 1000 50 > ancestry.jsonl
```

Run takes design, seed, absolute generation and checkpoint path.
It resumes a matching checkpoint and saves every 100 generations and
at completion. Use one writer per path. Trace deterministically rebuilds
a selected slot's three segment histories backwards from the requested
generation, up to 10,000. The three segments of slot 50 originated in
founder slots 54, 54 and 53. The edits table records actual changes
along those paths. Columns and slots are zero-indexed.

The suite leaves all 1,056 population snapshots in `development.jsonl`.
An independent Python interpreter checks all 12 original mapping scores
and the withheld silent and memory-wipe totals for all 67,584 controller
snapshots, including relatives and repeated time points. It reuses the
logged test orders. The full ecological and follow-up simulations are
protected by deterministic rerun comparisons. The suite also checks
restart in all nine designs, verifies ancestry, and regenerates the
report, trace and figure.

## v28.0 · The evolution of generalists

**Changing environments reduced specialization. No individual passed
the full transfer test.** After 1,000 generations the average score
on each individual's weakest test was 4.24 energy per day in replication,
compared with 1.42 for stable-world specialists. A controller that always
chooses the same outlet for free scores 5 on every balanced test.

The changing-world populations won 42 of 48 direct contests at generation
120. Their advantage did not persist. At generation 1,000 they won
6 of 24 initial contests and 16 of 24 replication contests.

### Life on four islands

The v26 graph VM and v27 local reproduction rules now run inside a
shared ecology. Each island has 16 agents. A lifetime lasts 32 days.
Only harvested food minus pulse fees affects selection. Agents receive
no reward for coverage, novelty, memory or generalization.

* Each island begins with its own wiring. After each eight-day season,
  it draws a new convention from the four familiar ones. Each island
  also has a daily 1/32 chance of a crash that clears both food stores
  and reverses the wiring before regrowth.
* For the last three seasons, half the slots on each island visit
  other islands. The travel group rotates with a random offset.
  Travelers keep their state and compete with residents. Reproduction
  takes place in the natal population. There is no reproductive mixing
  between islands.
* Each terminal symbol and outlet pair has a separate food stock.
  Primary stocks start at 40 energy and cap at 160. Daily growth
  alternates between plentiful and scarce seasons and varies by patch.
  All agents commit before food is divided. Correct visitors share
  the primary stock equally, up to ten energy each, with quarter-unit
  leftovers retained. The return to a strategy depends on how many
  other agents use it.
* Harvesting seeds a secondary patch on the opposite bank. Up to one
  third of the harvest becomes available the next day after existing
  secondary stock decays. An agent missing the main route can feed
  there. The possible sites and dispersal rule are supplied. Occupancy,
  depletion and yield depend on the evolving populations. Food stores
  reset at the start of each generation.
* A pulse costs 0.25 energy. After the choice, the meal amount in
  quarter units replaces the last symbol in register 10 for the next
  pulse decision. Memory cells, registers and lifetime link edits
  persist across migrations. Newborns inherit only the genome and
  mutation rate. Learning is possible but no update rule is imposed.

### Seven designs, two independent panels

Each panel contains 24 seeds. All seven designs run for 120 generations.
The full ecology and reference continue to 1,000. The five individual
controls are measured at generation 120 only.

| ID | Design | Change during evolution |
|---|---|---|
| 0 | Complete | All ecological mechanisms |
| 1 | Residents | No travel |
| 2 | Stable | Fixed wiring, constant regrowth and no crashes |
| 3 | Private | No sharing, depletion or secondary patches |
| 4 | Refill | Sharing remains, with no harvest depletion or secondary patches |
| 5 | Forget | Clear private state before each day |
| 6 | Reference | Local fixed wiring, full meals, no travel, competition, secondary food or meal feedback |

All frozen designs face the same tests. For the individual test, restart
the controller under each of six fixed mappings in each of two shuffled
orders of 64 single-link routes. Every symbol appears 16 times. Four
mappings were available in evolution and two were withheld. Harvest
feedback is available here, including to the reference. The wiring
must be inferred again after each restart. A pass requires strictly
more than five net energy per day on **all twelve** tests. This is a
finite behavioral criterion. The hand-written v26 scanner passes it.
Zero of 27,648 controller evaluations passed across all recorded
checkpoints. These include relatives and repeat observations of lineages.

| Generation 1,000 · net energy per day | Complete initial | Reference initial | Complete replication | Reference replication |
|---|---:|---:|---:|---:|
| Natal island mapping | 5.152 | 8.947 | 5.299 | 8.583 |
| Withheld mappings | 4.921 | 4.989 | 4.929 | 4.974 |
| Mean of individual minima | 4.400 | 0.988 | 4.244 | 1.419 |
| Shared ecology, each population alone | 3.186 | 2.983 | 3.320 | 2.962 |
| Mixed contest | 3.309 | 3.428 | 3.338 | 3.241 |

The mixed contests are a follow-up. For each of eight weather streams,
both designs occupy alternating slots on each island, then exchange
which design occupies the even slots. Every controller plays once per
stream. The contest measures earnings against other populations, while
the separate ecological test includes competition among relatives.
At generation 1,000 the complete design earned more in the separate
ecological test in 43 of 48 seeds but only 22 of 48 mixed contests.
Neither result establishes generalization to unseen wiring.

[Full report](experiments/tides_results.txt) · [Per-seed results](experiments/tides_runs.csv) · [Mixed contests](experiments/tides_contests.csv)

The report uses exploratory two-sided exact sign tests by seed, dropping
ties with no multiplicity correction. Silent and reset are withheld
tests without pulses or daily persistence respectively. Secondary is
energy per day from secondary patches in the separate ecology test.
The contest file contains seed, generation and summed quarter units for
complete and reference. Divide each sum by 65,536 for daily energy.

### Reproduce or continue

Use Bash, Python 3 and g++ with C++17 and UBSan. The suite regenerates
432 population checkpoints and 96 paired contest results. It checks
the raw log digest, compares summaries, verifies restart for all seven
designs and independently replays 5,376 individual mapping scores plus
the silent and reset controls with the Python VM.

```sh
bash experiments/tides_suite.sh
g++ -std=c++17 -O3 experiments/generalists.cpp -o tides
./tides run 0 181000 500 coast.state > gen500.json
./tides run 0 181000 1000 coast.state > gen1000.json
```

Arguments after run select design, seed, absolute generation and
checkpoint file. Checkpoints include the population and pedigree.
They are written every 100 generations and on completion. Use a single
writer per path. History storage grows linearly with generations.
The suite leaves individual scores in `tides.jsonl`. Each score is in
quarter units across 64 days, ordered by test shuffle then mapping.

## v27.0 · The evolution of evolvability

Local selection produced specialists. After 1,000 generations, home
energy improved over generation 120 in all 48 full-model runs. On a
new wiring convention the advantage over fresh founders failed to
replicate. The strongest result concerns adaptation to a specific
environment. Faster evolution in general remains an open question.

### What changes in v27

The simulator reuses the v26 graph VM with retained inputs and mutable
truth tables. Four islands each start with 16 random programs. On each
island one of the four familiar wiring conventions persists across days
and generations. All islands see the same sequence of routes. Every
generation starts a fresh 32-day lifetime. A meal pays ten energy and a
pulse costs 0.25. No measure of learning, diversity or novelty enters
selection.

* The first of three randomly sampled parents with maximal net energy
  reproduces. Equal scores allow neutral drift. The primary parent's
  mutation probability starts at 70%. Each birth has a 10% chance to
  change it by five percentage points in either direction, bounded by
  zero and 100%. The resulting probability governs one attempted edit.
* Edits can copy a successor node and route an edge through the copy,
  insert a random node, delete a node, redirect an entry or change an
  instruction or truth-table bit. A copy can subsequently diverge.
* One quarter of births attempt crossover. A distinct random donor
  with the same node count can supply the suffix after a nonzero cut.
  Its edges remain valid by construction. Unless pooling is enabled,
  both parents come from the offspring's island.
* The pedigree records primary and donor slots, attempted edit, rate
  and primary parent energy for every birth. Tracing both parents
  counts genealogical ancestors, including donors whose code may no
  longer contribute. Following primary edges alone measures bottlenecks
  along the clonal lines.

### Paired adaptation experiment

After 120 generations, evaluate the frozen population, then fork it.
One branch stays home and another experiences the opposite wiring on
each island. A third branch restarts from the original random founders.
Give all three 40 generations with matched routes and generation-level
random streams. Evaluate each on the same fresh 128-day home, reversed
and withheld tests. The withheld test uses v26's two unseen mappings
with occasional changes. Reversals swap familiar mappings. They are
unfamiliar to a particular isolated island but present elsewhere.

The response is net energy per day on reversed wiring after selection
there minus energy on that same test after continued home selection.
It measures the effect of selection in the new environment. The separate
founder comparison asks whether prior evolution improved the endpoint
after an equal opportunity to adapt.

| Design and mode number | Initial response | Replication response |
|---|---:|---:|
| 0 · Full model | +1.430 | +1.283 |
| 1 · Mutation chance fixed at 70% | +1.507 | +1.426 |
| 2 · Random insertion replaces duplication | +1.794 | +1.347 |
| 3 · No crossover | +1.303 | +1.261 |
| 4 · Parents sampled across all islands | +0.011 | +0.007 |
| 5 · Random reproduction regardless of energy | 0.000 | 0.000 |
| 6 · Wiring redrawn during life | +0.046 | −0.059 |

Mode 6 shares changing wiring across islands. Its reversal complements
that changing stream. The drift branches produce identical genomes
because their reproduction ignores energy. The full model's reversal
response was positive in 23/24 seeds in each panel. Its advantage over
fixed mutation, random insertion or no crossover was inconsistent.
Pooling nearly eliminated local adaptation. At generation 120, the
full model averaged four surviving primary founders and 8.04 ancestors
including donors in replication. Pooling left 1.125 and 2.875.

The duplication diagnostic tracks the last pair until another copy,
deletion or crossover. It replaces the copy with the current source
instruction and retests home energy. In replication, 4.92 of 64 agents
on average had a tracked pair with different instructions and only
0.17 showed a score change. This limited test can miss earlier
divergence, effects in other environments and changes with equal payoff.

### Longer follow-up

After inspecting the first 1,000-generation restart test, we extended
all 48 full-model seeds. These exploratory continuations share the
first 120 generations with the shorter runs. Later training keys skip
the home test key and use a separate range to avoid overlapping
neighboring runs.

| Full model | Initial | Replication |
|---|---:|---:|
| Home energy at 120 generations | 5.986 | 5.909 |
| Home energy at 1,000 | 7.862 | 8.160 |
| Withheld energy at 1,000 | 4.943 | 4.980 |
| Mean mutation chance at 1,000 | 42.66% | 45.60% |
| Reversed energy before adaptation at 1,000 | 2.982 | 2.744 |
| Reversed energy after 40 generations there | 5.704 | 5.687 |
| Fresh founders after the same 40 generations | 5.167 | 5.668 |
| Experienced populations beating fresh founders | 20/24 | 10/24 |

With 120 generations of history, experienced populations beat fresh
founders in 9/24 and 11/24 comparisons. With 1,000 generations the
initial advantage did not repeat. Stronger specialization can increase
the reversal response simply by lowering the stay-home branch's score.
Lower mutation rates alone do not establish greater evolvability.
The reports use paired two-sided exact sign tests by seed, excluding
ties, with no adjustment for multiple exploratory comparisons.

[Main report](experiments/islands_results.txt) · [336 runs](experiments/islands_runs.jsonl) · [Extended report](experiments/islands_extended.txt) · [48 long runs](experiments/islands_extended.jsonl)

In the raw records, before, stay, flip and fresh contain summed home,
reversed and withheld energy in quarter units, summed mutation rates
in percentage points, divergent pair count and changed-score count.
Divide energy by 32,768 and rates by 64 to obtain the reported means.

### Reproduce and resume

Use Bash, Python 3 and g++ with C++17 support. The suite compares all
384 records and both reports, checks cross-process restart in each
mode, and independently reconstructs the pedigree and pre-fork scores
of seed 171000 per mode using Python. It also checks a 1,000-generation
restart against an uninterrupted run.

```sh
bash experiments/islands_suite.sh
g++ -std=c++17 -O3 experiments/evolvability.cpp -o islands
./islands run 171000 0 500 island.state
./islands run 171000 0 1000 island.state
./islands assay island.state
./islands lineage island.state 0 > ancestry.csv
```

The run arguments are seed, mode, absolute target generation and file.
An existing checkpoint resumes with matching seed and mode. Writes use
a temporary file and rename every 100 generations and at exit. Keep one
writer per path. History is kept in memory and on disk and grows linearly
with generations. The assay leaves the checkpoint untouched. In the
lineage CSV a donor of −1 means no crossover. Edit codes 0 through 4
mean no edit, field edit, duplication, random insertion and deletion.
Generation zero founders appear as parents of the first generation.

## v26.0 · The origins of abstraction

**The graph programs did not reliably learn variable binding.** Across
five designs, no frozen controller passed all 24 binding cases. A
hand-written program using the same instruction set passed every case.
On the replication panel it reached 95.46% accuracy on withheld symbol
mappings, where the base evolved programs reached 48.92%.

### A graph that can change during life

This controlled follow-up to v25 replaces state tables with small
programs. Four entry points handle choosing a pulse, receiving the
reading, seeing each symbol and choosing the outlet. Entry points may
share nodes. Programs start with 12 random nodes, six writable byte
registers, a current input and a constant one. The low bit of register
zero chooses an outlet. Its value modulo nine selects silence or one
of eight symbol and input-port combinations before the route is visible.

* Each node has a normal and alternate edge. Programs can copy, add,
  XOR, load literals, branch on equality and stop. A call saves the
  continuation. Return resumes it, allowing nested reusable subroutines.
* Writes allocate sparse cells at register-selected addresses. Reads
  from unwritten cells yield zero. Programs can bind a value to a key
  and retrieve it later. The reference scanner uses the symbol as key.
* A link instruction can redirect a node's normal edge for the rest
  of the lifetime or until another edit. The override takes effect on
  subsequent visits. Register values select both endpoints.
* Heritable edits redirect entries, change instructions, insert nodes,
  copy a successor or delete a node and repair its incoming edges.
  Only the inherited graph passes to offspring. Registers, cells and
  modified links start empty at birth.

The event budget is 12 instructions, including calls. A stack is local
to one event. Registers, cells and link changes persist between events.
The event budget and byte addressing are finite. The graph size has no
separate preset ceiling.

### Procedural worlds and selection

Wiring is sampled at birth and redrawn with probability 1/16 each
subsequent day. Each link has a uniform symbol. Routes start with one
link and continue with probability 1/3 after each link. This produces
fresh routes without a curriculum or a fixed maximum route length.
The symbol alphabet and underlying training mechanisms remain finite.

As in v25, food starts on the left. Tables 0011, 1100, 0101 and 1010
specify which of four symbols swap the ports. A paid pulse through
one symbol can enter either port. The outlet is observed before the
route, with no harvest feedback. A correct meal pays ten energy and a
pulse costs 0.25. Nothing else affects selection. Every generation
uses 64 days shared by 64 agents. The best of three random draws
reproduces per birth, with a 70% mutation attempt rate. After 180
generations all inherited graphs are frozen.

Two panels each use 24 seeds per design. Designs 0–2 share seeds.
Design 0 has all base operations, 1 holds the node count at 12 and 2
disables lifetime rewiring during evolution. For design 2 the static
replay is its native condition. Its ordinary replay re-enables rewiring.
A follow-up on new seeds gives both designs 3 and 4 a mutable 16-bit
truth table for a Boolean operation on two two-bit operands. In 3
three spare input registers stay zero. In 4 they retain the last pulse
action, reading and route symbol. Both start from identical genomes.

### Frozen transfer tests

Each evaluation uses 256 new days. The two withheld mappings are 0110
and 1001. In the unseen valve mechanism, symbols zero and one force
their output independently of the input port. Right-port probes can
distinguish this change. A separate length-five test is a distribution
shift since geometric training routes can already reach five links.

| Accuracy | Initial | Replication |
|---|---:|---:|
| Base graph on ordinary wiring | 50.32% | 50.25% |
| Fixed node count on ordinary wiring | 50.70% | 49.92% |
| Rewiring disabled in evolution and replay | 50.76% | 50.78% |
| Base graph on withheld mappings | 50.04% | 48.92% |
| Base graph on valves | 49.22% | 49.58% |
| Base graph on five links | 49.19% | 51.27% |
| Truth table with transient inputs | 51.51% | 50.92% |
| Truth table with retained inputs | 53.28% | 50.79% |
| Retained inputs on withheld mappings | 51.92% | 50.69% |
| Reference scanner on base panel withheld mappings | 96.01% | 95.46% |

The scanner cycles through four left-port pulses and uses indirect
writes and reads to accumulate the parity of the route. It is an
authored feasibility check and never enters evolution. A forced valve
can invalidate its assumed parity rule.

For the binding diagnostic, restart each controller under each of six
mappings. Give it 16 days of single-symbol routes cycling through all
four symbols. From the same history test all four possible next
symbols separately. A pulse is still allowed before that symbol.
Passing all cases would demonstrate successful behavior on this finite
test. It would not by itself establish an internal abstraction.

[Full results](experiments/abstraction_results.txt) include energy,
operation counts, binding tests and replays disabling pulses, memory
cells, calls, rewiring or persistence between days. Counts include
related genomes. Comparisons use seeds as units with exploratory
two-sided exact sign tests, dropping ties and without multiplicity
adjustment. The results constrain these designs and search budgets.
They do not rule out other ways of evolving the behavior.

### Reproduce offline

Run with Bash, g++ supporting C++17 and UBSan, Python 3 and GNU coreutils.

```sh
bash experiments/abstraction_suite.sh
```

The suite runs graph contracts, regenerates all 240 populations, checks
the log digest and compares the report. An independent Python VM
regenerates the worlds and checks the aggregate scores and operation
counts across 138,240 frozen trajectories. The local log
`abstraction.jsonl` contains every genome and its population's scores.

## v25.0 · The origins of understanding

**Calibration emerged under cheap sensing. Transfer to unfamiliar
symbol meanings failed.** In replication, agents tested a symbol on
86.34% of days at a cost of 0.25 energy, compared with 1.34% at a cost
of two. Accuracy rose from 53.92% to 71.79% on familiar wiring but
reached only 48.97% on two withheld sensor conventions. A supplied
scanner reached 95.27% on those same withheld tests.

### What changes from v24

This follow-up keeps the two-port routing problem and replaces the
known link labels with four symbols. A hidden wiring table maps each
symbol to straight (0) or crossed (1). Food starts on the left. Once per
day, before seeing the route, the agent can send a pulse from the left
through any one symbol to observe its outlet. It can also skip the test.
It then reads a route one symbol at a time and chooses an outlet once.
A correct harvest pays ten energy. Selection uses only harvest minus
pulse costs. No signal identifies the wiring, announces changes, reveals
meal outcomes or rewards learning.

The four training tables are 0011, 1100, 0101 and 1010. The remaining
balanced tables 0110 and 1001 are withheld except in the explicit
all-tables control. These are new combinations of familiar symbols.
Training routes have one, two or three links with probabilities 60%,
20% and 20%. Wiring is redrawn every 16 days and may repeat.

### Evolving controllers and three comparisons

A random four-state table specifies a pulse action, successors for
silence and both readings, four symbol transitions, an end transition
and an outlet in each state. Mutation can edit a field, split a state
or remove one. A joint controller carries the end transition into the
next day. The split design preserves the post-pulse state while a
temporary copy processes the route. Both use the same evolving table.
That separation is an architectural choice supplied by the experiment.

Each design has two independent panels of 24 seeds. Populations of
64 evolve for 180 generations, each with a fresh 64-day lifetime.
Each offspring copies the best of three random draws with a 70% chance
of a mutation attempt. Frozen populations then play 512 new days per
condition. Each lifetime starts in state zero.

1. With two-energy pulses the original variable-size design rarely
   investigated. Controls used four fixed states, random readings or
   training on all six tables.
2. On fresh seeds we compared joint and split state plus a split
   random-reading control. To balance opposite outlets, each generation
   used the four training tables in random order with identical routes
   across the four blocks. Tests still use independently drawn routes.
3. On another two panels we compared both prices under that balanced
   design, with separate random-reading controls. The price comparison
   matches initial populations, environments and random seeds. These
   sequential follow-ups are exploratory.

### Frozen results

| Measure | Initial | Replication |
|---|---:|---:|
| Original variable-size accuracy | 52.12% | 51.88% |
| Balanced split accuracy, first follow-up | 55.72% | 55.07% |
| Matched split accuracy, full price | 52.91% | 53.92% |
| Matched split accuracy, cheap pulses | 73.73% | 71.79% |
| Cheap pulses, trained on random readings | 53.88% | 53.05% |
| Cheap pulses, withheld wiring | 49.47% | 48.97% |
| Cheap pulses, five links on familiar wiring | 60.03% | 58.66% |
| Cheap pulses, five links on withheld wiring | 49.99% | 49.77% |
| Cheap pulses, net energy per day | 7.147 | 6.963 |

Lower price improved accuracy in 24/24 and 23/24 seed pairs. In both
panels, disabling pulses or replacing readings with random bits reduced
net energy in 24/24 pairs. Resetting memory between days reduced it
in 22/24 and 18/24 pairs with one replication tie. The hand-coded
scanner cycles through the four symbols, stores each latest reading
and computes the route using those readings. It beat the evolved
populations on familiar wiring in 48/48 comparisons. Repeated symbols
can cancel on even routes, so a no-information policy can exceed 50%
on mixed lengths. The report uses exploratory two-sided exact sign
tests across seeds, excluding ties, without multiplicity adjustment.

### Recovery, state reuse and unfamiliar mechanisms

After 16 single-link days, reverse every symbol meaning without warning.
For the cheap split design, replication accuracy was 64.89% on the
first new day, 78.44% on days two through four, and 79.02% on days
nine through sixteen. The agent can test a symbol even on day one.
These measurements show recovery in performance. They cannot establish
that agents explicitly recognize a reversal.

A separate diagnostic copies the same state after 16 pulse opportunities
into all four single-link devices and all 64 three-link devices with no
further sensing. Replication accuracy on familiar mappings fell from
79.21% to 65.19%. Reversing link order preserves the correct answer
but agents agreed with their own original choice only 74.43% of the
time. Replacing the final link by a valve that always sends food to
its left-input result reduced accuracy to 50.57%. Such a valve is
indistinguishable from an ordinary link using left-input pulses alone.

An exhaustive graph search pairs controller state with the correct
port after each nonempty route. For each symbol it follows the actual
transition and toggles the port only for a crossing. Exhausting the
reachable pairs without an error proves correctness for every nonempty
length under that mapping. Just 49 of 6,144 replication controller and
familiar-table pairs passed, and zero of 3,072 withheld pairs passed.
These counts include related agents. They do not measure independent
discoveries or demonstrate general understanding.

[Full campaign results](experiments/calibration_results.txt) include the control arms, paired comparisons and transfer counts.

### Reproduce offline

Use Python 3 and GNU coreutils from the repository root. The log stores
528 frozen populations. An independent interpreter checks the eight
aggregate score triples and reversal measurements for each population
using the shared world generator.

```sh
python3 experiments/calibration_checks.py
python3 experiments/calibration_campaign.py calibration.jsonl
sha256sum --check experiments/calibration.sha256
python3 experiments/calibration_checks.py calibration.jsonl
python3 experiments/calibration_report.py calibration.jsonl
python3 experiments/calibration_transfer.py calibration.jsonl
```

## v24.0 · The origins of theory

Can a controller use the result of an experiment on a different device?
In replication, **963 of 1,536** variable-size controllers solved every
possible route in this binary wiring model, including arbitrarily long
routes. Another **207** solved every training case but failed on a longer
route. We can identify the shortest failure for each of them.

### A source and a destination

The source uses v23's two gates. They start at the same observed level.
An agent can leave them alone or pay two energy to flip one and see the
resulting flow. The hidden driver selects which gate controls the flow.
At a separate device the same driver selects an input port. A sequence
of straight and crossed links carries food from that port to one of two
outlets. The controller reads the links in order and chooses an outlet
once. A correct harvest pays ten energy. No outcome feedback is available.

Each source row maps the initial level to an operation and two successor
states indexed by flow. Each state specifies a final choice and successors
for straight and crossed links. Founders have four randomly wired states.
Mutations can edit entries, split a state or remove one. A fixed-size
control allows only entry edits. A second variable-size control evolves
with a random source driver independent of the destination.

Each generation uses all 60 combinations of two levels, two drivers and
all binary routes of length zero through three. No staged curriculum,
bonus for transfer or state-count cost is used. Each of 64 births takes
the best of three random draws by net energy, with a 70% chance of a
mutation attempt. After 160 generations all controllers are frozen.
Two panels each use 24 seeds per design. Agent counts include descendants
with identical genomes. The seed is the unit for paired comparisons.

### Exact transfer results

| Measure | Initial | Replication |
|---|---:|---:|
| Variable-size controllers fitting all training cases | 1,196 | 1,170 |
| Correct at every length | 898 | 963 |
| Populations with at least one all-length solution | 24/24 | 24/24 |
| Mean states, including unreachable states | 15.36 | 14.54 |
| Correct at length 3 | 95.96% | 95.76% |
| Correct at length 4 | 94.43% | 94.72% |
| Correct at length 8 | 90.82% | 92.12% |
| Correct at length 32 | 85.01% | 87.69% |
| Length 32 with interventions disabled | 50% | 50% |
| Length 32 with state reset after the source | 50% | 50% |
| Length 32 with independent destination | 50% | 50% |
| Length 32 with inverted paid reading | 14.99% | 12.31% |
| Fixed-size control at length 32 | 88.18% | 86.45% |
| Random-source training control at length 32 | 50% | 50% |

An exact lookup keyed by level, gate-zero intervention result and whole
route solves all training cases. Its default left choice scores 50% on
new lengths. A supplied two-state solution can achieve 100% and eight
net energy. At length 32 variable-size populations averaged 6.505 and
6.780 energy. They beat free guessing in 22 and 23 seed pairs and the
fixed control in 12 and 17 respectively. The size advantage is
inconclusive. The report includes exploratory two-sided exact sign tests
excluding ties without multiplicity adjustment.

### How to check infinitely many routes

For each source case, pair the controller state with the correct port.
Follow both possible links from every reachable pair. Straight links
preserve the correct port and crossed links swap it. Breadth-first
search returns the first wrong output. If the search finishes without
a mismatch, every possible continuation stays inside the checked set
of at most twice the state count. Dynamic programming counts the exact
number of correct paths at each reported depth.

An independent checker propagates the difference between left and right
target counts at each state. For an n-state controller every reachable
state has a path of length at most n−1. Agreement through n checks
every outgoing edge from one such path per state. Thus the output
label of each reachable state is consistent under both transitions,
which suffices by induction. The checker verifies every shortest failure
length and replays its witness.

[Two frozen examples](experiments/relay_examples.json) show the first
replication controller in each category. At seed 1420001, index zero,
level zero and driver zero, route 1110 sends food right. The controller
chooses left. A one denotes a crossing. The first two rows encode the
source, with operation zero for passive and one or two for flipping the
first or second gate. The remaining rows encode states starting at zero.

### Where transfer breaks

In a follow-up, replace each of five links by a pair of pins. Assembly A
uses 00 for straight and 01 for crossed. Assembly B uses 11 and 10
respectively. Both preserve the same physical routes. Across all 128
source and route combinations, replication accuracy was 94.02% directly,
91.45% on A and 91.94% on B. The two assemblies elicited the same choice
90.51% of the time.

Reversing the sensor labels on the five direct links without warning
reduced accuracy to 5.98%. With odd length this changes the expected
parity and there is no calibration signal. This is a boundary of the
task. The proof covers familiar link semantics in new combinations.
A finite controller suffices, so these results do not establish an
explicit scientific theory or discovery of unfamiliar physical laws.

### Reproduce offline

Use Python 3 and GNU coreutils from the repository root.

```sh
python3 experiments/relay_checks.py
python3 experiments/relay_campaign.py relay.jsonl
sha256sum --check experiments/relay.sha256
python3 experiments/relay_checks.py relay.jsonl > examples.json
diff -u experiments/relay_examples.json examples.json
python3 experiments/relay_report.py relay.jsonl
python3 experiments/relay_adapters.py relay.jsonl
```

## v23.0 · The origins of experimentation

Can a population evolve actions whose only benefit is information for
later decisions? In this controlled follow-up to v22, agents paid to
change a gate after committing to a harvest. In replication, reversing
a single paid reading changed the next choice 92.37% of the time.
A simple fixed schedule still beat every evolved population.

### Two explanations for the same river

Each day both gates start at the same random binary level. One hidden
gate controls downstream flow and is the productive harvest location.
The driver starts fair and switches with probability 8% each day.
Passive observations look identical under either explanation.

1. Choose a harvest gate using the current level and private state.
2. Leave both gates alone or pay two energy to flip either one temporarily.
3. Observe the level of the controlling gate downstream. Update state
   for tomorrow. The gates reset and the intervention has no lasting
   physical effect.

A correct harvest pays ten energy. Agents never see harvest outcomes
or energy balances. This deliberately isolates intervention as the only
source of information about the driver. Selection uses total harvest
minus costs. There is no bonus for intervening, switching or learning.

As in v22, random tables map state and input to actions and successor
states. Here each row specifies a harvest, a gate operation and a next
state for each possible flow. All agents begin in state zero. Each of
120 generations shares a new 64-day river across 64 agents. The best
of three random draws reproduces per birth with a 70% chance of one
attempted table edit. Controls evolve separately with one state or
with four states and a random driver for readings only.

### Two independent panels

Each panel uses 24 seed pairs per comparison. Each final population,
including recent mutants, is frozen and evaluated for 512 fresh days.
All three designs face the same test river per seed. The first three
rows are percentages. Remaining rows give net energy per day.

| Measure | Initial | Replication |
|---|---:|---:|
| Paid interventions | 46.05% | 47.15% |
| Correct harvest | 79.76% | 81.11% |
| Correct harvest with random readings after intervention | 48.72% | 49.00% |
| Normal | 7.055 | 7.168 |
| Disable operations and remove fees | 4.813 | 5.067 |
| Randomize the driver for readings only | 3.978 | 4.011 |
| Invert every paid reading | 1.079 | 0.929 |
| Reset state daily | 3.733 | 4.046 |
| Evolved with random readings | 4.944 | 4.834 |
| Evolved with one state | 4.922 | 4.695 |
| Fixed driver | 8.316 | 8.568 |
| 2% daily switch probability | 7.954 | 8.162 |
| 25% daily switch probability | 5.452 | 5.478 |
| Independent daily driver | 4.109 | 4.174 |
| Hand-coded intervention every day | 7.191 | 7.193 |
| Hand-coded intervention every third day | 7.903 | 7.896 |

Disabling operations reduced energy in 24/24 seed pairs in each panel.
The periodic reference starts by harvesting gate zero, intervenes from
day one and carries forward the last identified driver. The three-day
schedule beat the evolved populations in 48/48 comparisons. It benefits
from a supplied decoding rule and timer. The report includes all tested
intervals and exploratory two-sided exact sign tests by seed, dropping
ties with no multiple-comparison adjustment.

### What did one operation accomplish?

First, substitute the opposite reading at each naturally occurring
intervention with a following day. Keep tomorrow's level fixed. The next
harvest choice changed in 91.06% and 92.37% of cases, averaged by seed.

Next, cancel just one operation, refund its cost and provide the passive
reading instead. Both copies then act freely on identical future rivers.
The table reports mean cumulative energy for acting minus skipping.
Only operations with eight future days qualify. We average within each
population first. Overlapping comparisons cannot be added together.

| Horizon | Initial | Replication |
|---|---:|---:|
| Same day | −2.00 | −2.00 |
| Through next day | +1.76 | +2.43 |
| Through four more days | +4.91 | +6.32 |
| Through eight more days | +5.25 | +6.84 |

The behavior demonstrates profitable use of delayed information within
this designed task. A learned association between an action and a
reading suffices. The experiment cannot establish deliberate planning
or an internal causal model. When the driver changes independently each
day, agents still pay for obsolete information and earn less than the
expected five energy from freely guessing.

### Reproduce offline

Run with Python 3 and GNU coreutils from the repository root.
The checksum covers all 144 frozen populations, scores and branching
counts. A separate interpreter checks all nine aggregate score triples
per population using the same river generator. Contract tests compare
the branching calculations with full replay on synthetic trajectories.

```sh
python3 experiments/gates_checks.py
python3 experiments/gates_campaign.py gates.jsonl
sha256sum --check experiments/gates.sha256
python3 experiments/gates_checks.py gates.jsonl
python3 experiments/gates_report.py gates.jsonl
```

## v22.0 · The origins of doubt

Would a forager pay to check a familiar signal after it starts failing?
In replication, the evolved populations checked on **10.2%** of trips
during reliable periods and **41.1%** during unreliable periods.
Earlier experiences still influenced checking when the last trip matched.
A simple hand-written strategy earned more energy in 23 of 24 replication
seeds. Selective checking emerged, but its extra complexity has no
demonstrated advantage over this reflex.

### Environment and selection

This controlled follow-up to v21 isolates changes in trust across trips.
The earlier delayed foraging and continuous worlds remain available.
Each trip has an independent fair food location and a free directional
cue. Its accuracy cycles between 96% and 50%, with 24 trips at each
plateau and eight intermediate steps in each direction. Agents see
neither time nor reliability. Before committing they can spend two
energy for a second reading, independently correct 90% of the time
conditional on food location. A meal pays ten. Only net energy affects
reproduction. Agents receive the meal outcome after choosing.

A random four-state controller maps state and cue to a purchase decision,
then to a direction and next state using the available reading and eventual
meal outcome. Each lifetime starts in state zero. There is no prescribed
update rule for trust. For 120 generations, 64 agents share a new 64-trip
cycle with random starting phase. Each birth copies the best of three
random draws with a 70% chance of attempting a single table edit.
Two controls evolve separately under the same seed numbers. One has a
single state and the other has four states with a constant 96% reliable cue.

### Frozen populations on fresh weather

Each panel contains 24 independent seeds per design. Each final agent
plays 512 trips on the same test weather as its paired controls. The
regular test starts at high reliability. The abrupt test skips ramps
and the slow test doubles the duration of each phase.

| Measure | Initial | Replication |
|---|---:|---:|
| Check during reliable plateau | 12.08% | 10.21% |
| Check during unreliable plateau | 43.44% | 41.10% |
| Overall accuracy | 79.34% | 79.48% |
| Net energy per trip | 7.375 | 7.434 |
| Memory reset each trip | 6.980 | 6.988 |
| Random meal feedback, actual payoff retained | 6.972 | 7.022 |
| Purchases disabled | 6.817 | 6.874 |
| Separately evolved single state | 6.933 | 7.035 |
| Raised on reliable cues | 7.148 | 7.308 |
| Abrupt transitions | 7.421 | 7.437 |
| Slow transitions | 7.438 | 7.434 |
| Follow cue, buy and use second reading after a miss | 7.457 | 7.623 |

Both panels showed more checking at low reliability and higher net
energy than the single-state controls in 24/24 seed pairs each.
The last row is a post hoc reference policy starting without a purchase.
The evolved populations beat it in 11/24 and 1/24 pairs respectively.
These comparisons use the whole population including recent mutations.

### Changing only the past

For each population we replayed 64 paired histories per condition.
Primary and potential secondary readings stay fixed. We move food
away from the primary cue on either one or four randomly selected trips
out of eight, compared with zero. After zero, one or four further
cue-correct trips, we average over all four current reading combinations.
These synthetic interventions can produce unusual sequences.

| Change in checking probability, percentage points | Initial | Replication |
|---|---:|---:|
| One misleading cue | +14.37 | +13.70 |
| Four misleading cues | +34.02 | +33.91 |
| Four followed by one correct cue | +19.16 | +18.68 |
| Four followed by four correct cues | +4.30 | +4.45 |

In a separate diagnostic with 128 pairs per seed, we kept only pairs
with identical observations, purchase, choice and meal on the intervening
ninth trip. Four earlier errors increased checking on trip ten by 8.19
and 9.74 points. This conditional comparison shows history dependence
in a subset. It cannot establish explicit confidence estimates or
subjective doubt. The report uses exploratory two-sided exact sign tests
across seeds, excluding ties, without multiplicity correction.

### Reproduce offline

Run from the repository root with Python 3 and GNU coreutils.
The log contains all 144 frozen populations and their measurements.
The independent table interpreter rechecks all ten score summaries per
population, sharing the weather generator. The checksum covers the full
log including history probes.

```sh
python3 experiments/doubt_checks.py
python3 experiments/doubt_campaign.py doubt.jsonl
sha256sum --check experiments/doubt.sha256
python3 experiments/doubt_checks.py doubt.jsonl
python3 experiments/doubt_report.py doubt.jsonl
```

## v21.0 · Delayed information and the cost of memory

When the only useful cue disappears before a choice, can evolution find
a way to retain it? In the larger replication, agents chose correctly
60.18% of the time. Clearing their cells between steps reduced that to
50.82%. Reversing the cue reduced it further to 40.03%.

### Design

This is a controlled foraging experiment alongside the continuous v20
world. It narrows the variable-length rule controller to three inputs
(constant, cue and location), binary cells and a route choice. This
removes inventories and public marks that could carry information around
the memory intervention. The continuous simulator is unchanged.

A hidden resource side is drawn independently each trip. Upstream the
cue indicates that side with probability .85. After two transit steps
the agent commits at a fork. The cue is absent during transit and at
the fork. Only the final choice counts. A fair coin supplies unwritten
choices. Food is scored after commitment with no further observation or
action before settlement. Agents receive no correctness feedback as input.

Each founder has six random conditional writes and one cell. Births can
change rules, rule order and cell count. In each of 100 generations, the
best of three random candidates reproduces per birth, with a 60% mutation
attempt rate. A meal pays ten energy. Every rule test, allocated cell per
step and successful write costs 1/128 energy. Selection uses net energy
over twelve trips. Matched reactive populations clear cells before each
step and retain within-step computation. There is no reward for memory.

### What changed across campaigns

Each panel uses 24 seeds and evaluates all final agents on 128 new trips.
The initial constant-write design rarely benefited from memory. A second
design permits a rule to copy the low bit of any sensor or cell. We then
increased population size using the same seeds and weather as the smaller
copy-enabled runs. These sequential comparisons are exploratory. Larger
populations also get more total births and evaluations.

| Design | Agents | Initial accuracy | Replication | Net benefit of retaining cells, initial / replication |
|---|---:|---:|---:|---:|
| Constant writes | 20 | 50.53% | 48.82% | 1/24 · 0/24 |
| Copy enabled | 20 | 52.31% | 51.46% | 3/24 · 1/24 |
| Copy enabled | 100 | 62.44% | 60.18% | 13/24 · 11/24 |

The last column compares each frozen population with itself under erasure.
Every remaining comparison tied. In the large replication the mean gain
was 0.936 net energy per trip. Against separately evolved reactive
populations, persistent populations won 15/24 comparisons (one-sided
sign test p = .154), so that stronger comparison was inconclusive.

### Transfer and competition

| Frozen large populations | Initial | Replication |
|---|---:|---:|
| Normal | 62.44% | 60.18% |
| Cells erased | 50.42% | 50.82% |
| Cue absent | 50.42% | 50.78% |
| Eight transit steps | 62.44% | 60.18% |
| Resource on side one 80% of trips | 58.00% | 59.96% |
| Random cue | 50.28% | 49.64% |
| Inverted cue | 37.76% | 40.03% |
| Mapping flips halfway through | 49.78% | 49.56% |

Against reactive opponents from the next independent seed, persistent
agents took 43.47% of available food in replication. Opponents took
32.43% and 24.10% went unclaimed. Each pair splits a meal if both choose
correctly. This is a frozen contest, without competitive coevolution.
Longer delays preserved performance, but the reversal exposed reliance
on the original mapping. These results establish neither general reasoning
nor the ability to relearn a changed mapping.

### Reproduce v21

Run with Python 3.10+ and Bash. The suite uses temporary logs, independently
replays decisions and energy accounting, and checks all six log digests.
The final two commands retain a single replication for inspection.

```sh
python3 experiments/passage_checks.py
bash experiments/passage_suite.sh
python3 experiments/passage_campaign.py --copy --large --holdout --log routes.jsonl
python3 experiments/passage_checks.py routes.jsonl 1140000 100
```

## v20.0 · The cost of computation

Controllers can gain and lose rules, modules and memory cells. The world
still uses the v19 ecology, including its resource limits, hazards,
construction, voluntary transfers and overlapping generations. No score
rewards controller size, learning or signaling.

### Run a world

Python 3.10+ and its standard library suffice. Repeat the first command to
continue. Keep each seed and regime in its own database. The original
v19 engine remains available with `--regime society`.

```sh
python3 experiments/runtime.py --regime adaptive --db brain.sqlite --seed 1020000 --rounds 100
python3 experiments/runtime.py --db brain.sqlite --inspect 100
```

### What can evolve

Each founder has three modules of four conditional writes and one private
four-state cell. A rule compares a sensor or memory cell with an integer
and can write a cell or one of eleven action outputs. Later rules can use
earlier writes. Sensors cover inventory, previous delivery and harvest,
local resources, region, stones, irrigation, the public signal, the report
at the agent's own address and a constant. Rules select which inputs to
use. There is no preset limit on module count, rule count, cell count or
signal magnitude beyond available resources. Each daily pass is finite.

The action interface is supplied. The controller acts once before movement,
so it commits to social decisions before seeing today's partner or shipment.
This changes v19's decision timing. An unwritten gather choice samples
either crop uniformly. In early pilots a constant default led all eight
worlds to extinction within 32 days. All reported runs use fresh seeds
and the random fallback. Other defaults are zero and the signal defaults
to silence (symbol 2). A signal's presence does not establish meaning.

Offspring start with empty private cells. With probability 0.6 a birth
attempts a mutation. It can edit a rule, insert or delete a rule, duplicate
or delete a module, change memory capacity or reorder modules. Removing a
cell redirects out-of-range reads and resamples invalid writes. The fixed
control restricts mutation to rule edits. It can still change its wiring.

Each cell, module, rule test and successful write costs one work unit
per day. The adaptive regime charges one energy per 128 units, carrying
fractions within a lifetime. Free removes this charge. Expensive multiplies
it by four. Fixed pays the adaptive rate. These are modeled costs. They
exclude the simulator's overhead and the cost of representing large symbols.

### Evidence

Eight long runs used two starting seeds crossed with four regimes.
Seven reached day 40,000. The first adaptive world went extinct on day
36,136. Its replication reached a depth of 2,085 parent-to-child steps.

| Regime | Terminal rules per resident, initial / replication | Terminal cells, initial / replication |
|---|---:|---:|
| Adaptive | extinct / 28.63 | extinct / 7.00 |
| Free | 72.54 / 47.04 | 11.58 / 28.17 |
| Fixed | 12 / 12 | 1 / 1 |
| Expensive | 18.42 / 11.46 | 1.42 / 4.92 |

Two additional 1,000-day panels use 12 seeds each, including the long
seeds. The 96 short trajectories therefore include eight prefixes.
Means below weight worlds equally. Rule counts exclude extinct populations.
Meals per scheduled day include zeros after extinction.

| Regime | Survivors | Rules, initial / replication | Meals, initial / replication |
|---|---:|---:|---:|
| Adaptive | 23/24 | 10.73 / 11.96 | 12.20 / 11.49 |
| Free | 24/24 | 15.46 / 11.94 | 12.43 / 10.95 |
| Fixed | 24/24 | 12 / 12 | 12.59 / 11.71 |
| Expensive | 21/24 | 8.90 / 6.86 | 9.25 / 7.40 |

An exploratory fork after day 1,000 compared meals over the next 32 days.
Clearing private cells daily changed the total in one of 24 adaptive
worlds, by one meal. Reversing module order once reduced meals in 12
worlds and increased them in two. One extinct world necessarily tied.
The memory intervention preserves within-day computation, inventory and
other ecological state. Extra capacity alone is weak evidence of learning.

The log counts distinct sensor references, potential emitted symbols,
observed symbols among survivors and structural lineage turnover. A new
lineage label starts after four inherited changes in cell count or module
lengths. It establishes at four simultaneous members and is counted as
lost if no member holds the label at the end. Descendants can carry new
labels. This bookkeeping cannot establish reproductive isolation or
biological speciation. These runs do not establish open-ended growth.

## v19.0 · One world, overlapping generations

Population turnover, private memory, public signals, construction, exchange
and institutions now run on the same clock. Seven of eight long worlds
survived 50,000 days. Every survivor ended with descendants of only one
of its two founding regions. One world went extinct on day 713.

### Run and resume

From the repository root, use Python 3.10+ and its standard library.
Repeat the first command to continue from the last committed day. Use
a separate database for each seed and regime. Zero rounds runs until
interruption or extinction.

```sh
python3 experiments/runtime.py --regime society --db world.sqlite --seed 910000 --rounds 100
python3 experiments/runtime.py --db world.sqlite --inspect 100
python3 experiments/society_checks.py
python3 experiments/society_campaign.py --log world1
python3 experiments/society_campaign.py --holdout --log world2
sha256sum --check experiments/society.sha256
```

Campaigns use the same transition in memory, recording totals and
checkpoints every 1,000 days. CI compares the complete logs with the
original run digests. The interactive ledger stores every day, including
the agents, genomes, inventories and public state.

### What interacts

This is a new synthesis of v11–18. Earlier experiments remain available
with their original parameters. The world starts with 16 random agents,
four patches and 24 addresses. Each day residents act in shuffled order.

- **Learning and transmission.** A private bit and a public patch mark
  modify the inventory-based harvest choice. The outcome selects a new
  private state and outgoing mark. All rules mutate independently.
  Offspring start without private memories. A mark can outlive its writer.
- **Production.** Crops regenerate with alternating seasons and random
  shocks. Aptitude and stacks of two or more stones raise harvest capacity.
  Three movable stones per patch are conserved. Irrigation boosts regrowth,
  decays and can be destroyed. Moving a stone costs one energy, building
  irrigation costs four and migration costs two. Cross-region migration
  becomes possible after day 60.
- **Associations.** Adjacent patches pair residents by inherited links
  then random proposals with mutual veto. Reports and renewed partnerships
  attach to addresses, while private encounter histories track individuals.
  Residents can ship goods, publish reports, renew or sanction. A shipment
  costs one energy. Sanctions cost one and remove three from the recipient.
- **Demography.** A meal uses one of each crop and provides ten energy.
  Upkeep costs three. Death occurs at age 32 or energy exhaustion.
  A resident with at least 56 energy and a local vacancy can transfer 32
  energy to a newborn. Half of births resample one of 70 policy entries.
  No group score, immigration from outside or restart rescues a population.

### What happened

| Seed | Days | Maximum lineage depth | Final population | Surviving region of origin |
|---|---:|---:|---:|---|
| 910000 | 50,000 | 2,647 | 24 | West |
| 910001 | 50,000 | 2,649 | 24 | East |
| 910002 | 50,000 | 2,672 | 24 | East |
| 910003 | 50,000 | 2,659 | 24 | West |
| 920000 | 50,000 | 2,669 | 24 | East |
| 920001 | 50,000 | 2,671 | 24 | West |
| 920002 | 50,000 | 2,640 | 24 | East |
| 920003 | 713 | 37 | 0 | Neither |

Depth counts parent-to-child steps from a founder. Origin is an ancestry
label. Its fixation alone cannot distinguish selection from drift or
establish conquest. Across 8,346,921 agent-days there were 262,542 births,
89,502 shipments, 13,494 encounters with opposite goods flowing both ways,
and 29,270 exposures to marks left by dead writers. Exposure alone does
not prove cultural learning.

### Matched 600-day controls

Mean meals per world per scheduled day, with zeros after extinction.
Each column uses 16 seeds starting at 910000 or 920000, including the
first four long-run seeds. Each treatment evolves from the same founders.

| Regime | Initial | Replication |
|---|---:|---:|
| society · all mechanisms | 15.85 | 14.17 |
| silent · no patch signals | 17.17 | 17.02 |
| amnesia · private harvest bit cleared | 15.12 | 15.14 |
| bare · no stone moves or irrigation | 13.07 | 11.72 |
| isolation · no pair contact | 15.60 | 14.46 |
| anonymous · compulsory matching without institutions | 14.12 | 13.56 |
| sealed · no migration | 12.37 | 11.80 |
| reset · clear structures, marks, reports and links daily | 9.99 | 5.82 |

Disabling patch signals increased average meals in both short campaigns.
Clearing persistent public state reduced them. These are descriptive
comparisons. Clearing several mechanisms together cannot identify which
one mattered, and short-run effects may change over thousands of generations.

## v18.0 · Scarcity, migration and survival

**Scarcity did not make shipping advantageous on average.** At maximum
pressure in replication, 21 of 32 open worlds survived, compared with
all 32 where shipping was disabled and just four without irrigation.
The sharpest contrast was in population size. Living agents ate on 53.5%
of days with shipping and 54.8% without it.

### A changing valley

Two separately seeded populations of 12 start in separate regions. Each
region has two patches with opposite native crops and eight places each.
After 60 days agents can cross into the corresponding patch of the other
region. Movement costs two energy, with random priority for scarce places.
Agents compete for finite crop stocks in the same random order.

Each crop starts at 12 and caps at 16. Wet and dry seasons alternate
every 15 days in opposite phases. Native crops get seven or five growth
attempts, marginal crops four or three. Pressure is the percent failure
chance for each marginal attempt. Native failure is half, rounded down.
Each patch independently risks a 2% daily disaster clearing crops and
irrigation. Agents may spend four energy to add one of two persistent
irrigation levels. Each level adds one unit per crop on ordinary days.
One level decays every 20 days.

Agents harvest up to two units of their inherited specialty or one of the
other good. The v16 inventory and receipt rules govern gathering and
unilateral dispatch. Agents in opposite patches of a region pair by random
order. Unmatched agents keep their goods. Each shipment costs one energy.
A meal consumes one of each good for ten energy. Inventory lasts until
death. There are no v17 reports, vetoes, renewals or sanctions in this
experiment. The comparison isolates access to shipping within this ecology.

Founders start with 48 energy. Daily upkeep is four. Residents die at
zero energy or age 64. At 64 energy or above a resident with room in its
patch gives 32 energy to a newborn. Each birth has a 50% chance of
resampling one policy entry. No group score or explicit social bonus
affects reproduction. Irrigation is a supplied option.

### Results on fresh seeds

Each campaign uses 32 seeds across five pressures and seven conditions.
The table shows mean meals per world per day over days 121–240. Extinct
worlds contribute zeros. The last column counts open extinctions by day
240 in replication.

| Pressure | Open initial | Open replication | No shipping replication | No irrigation replication | Extinct |
|---|---:|---:|---:|---:|---:|
| 0 | 13.88 | 13.83 | 20.25 | 8.02 | 4/32 |
| 25 | 11.21 | 10.39 | 17.52 | 5.20 | 3/32 |
| 50 | 7.19 | 7.95 | 14.22 | 3.08 | 6/32 |
| 75 | 3.77 | 4.43 | 10.79 | 1.05 | 8/32 |
| 100 | 2.17 | 2.40 | 7.58 | 0.26 | 11/32 |

All open worlds reached day 60. At maximum pressure, eight initial and
five replication worlds were already extinct when a matched intervention
stopped shipping after day 120. Keeping shipping won on meals in 6/11
non-ties initially and 1/15 in replication. The late cutoff result did
not replicate consistently. Long-run differences can include selection,
migration and population changes. These comparisons do not establish an
individual benefit from withholding a particular shipment.

Other conditions keep borders shut, suppress disasters or raise pressure
gradually from zero to the target over 240 days. Ramping to 100 yielded
7.16 daily meals in replication. It also exposes worlds to less total
stress, so this alone cannot establish adaptation. Seeds recur across
conditions. The experimental unit is the seed within a pressure level.

### Reproduce v18

Python 3.10+ and the standard library suffice. Each JSONL row stores
matched summaries. Replay checks stocks, energy flows, population caps,
births, deaths and identical histories before interventions.

```sh
python3 experiments/valley_checks.py
python3 experiments/valley_campaign.py --log first.jsonl
python3 experiments/valley_checks.py first.jsonl 810000
python3 experiments/valley_campaign.py --holdout --log second.jsonl
python3 experiments/valley_checks.py second.jsonl 820000
```

## v17.0 · Voluntary associations under individual selection

**Agents mostly avoided partnerships.** In replication they spent 1.54%
of agent-days paired. Opposite goods flowed both ways on just 0.69% of
agent-days. Average energy beat compulsory random matching but fell short
of populations evolved in isolation.

### Design

Twelve towns, six per resource region, use v16's production, meals and
freight. Each resident gathers even when alone. A shipment costs one
energy and a meal yields ten. Each birth copies the best of three randomly
sampled residents in its own region by individual net energy. With 50%
probability one of 30 policy entries is resampled. There is no shared
fitness, cooperation bonus or prescribed meaning for a report.

- Unattached towns receive one random proposal across regions each day.
  Both must consent. They can choose to retain a partner by mutual renewal.
  Partner choice here is a veto and renewal, without ranking candidates.
- Consent depends on the last private encounter (unknown, no receipt or
  receipt) and the last public report about that town (unknown or one of
  two symbols). The partner can publish either symbol or leave the previous
  report unchanged. Reports are unverified.
- After simultaneous shipping, receipt of nothing, a local good or an
  imported good selects independent renewal, reporting and sanction rules.
  A sanction costs one energy and removes three from the partner. Agents
  cannot observe fines directly. Fines affect selection, so turning them
  off in frozen tests only changes costs.
- Every cohort replaces all residents. Only public reports and renewed
  links persist at town addresses. Inventories and private memories reset.
  A new resident can decline renewal after the first inherited encounter.

### Two campaigns

Each campaign uses 64 matched seeds, 80 training cohorts of 16 days and
eight fresh 24-day evaluation cohorts. Each test begins without records or
links. Frozen residents are reassigned within regions at each turnover.
The seed is the independent unit. Energy is per resident per day.

| Training and evaluation | Initial | Replication |
|---|---:|---:|
| All options | 6.033 | 6.125 |
| Sanctions unavailable throughout | 6.134 | 6.118 |
| Compulsory random matching, no sanctions | 5.227 | 5.068 |
| Isolation throughout | 6.205 | 6.172 |

Full populations beat evolved isolation in 3/64 initial and 6/64 replication
seeds, with 33 ties in each. Against evolved compulsory matching they won
39/61 and 40/58 non-ties. Compulsory matching still allows withholding
goods. That treatment also removes renewal and sanctions.

### What the records changed

| Frozen full policies | Initial | Replication |
|---|---:|---:|
| Clear records and links at turnover | 5.888 | 6.075 |
| Hide private encounter history | 6.006 | 6.081 |
| Hide public reports | 5.663 | 5.858 |
| Rotate reports between towns in the same region | 5.930 | 6.055 |
| Disable sanctions | 6.090 | 6.134 |
| Disable renewal | 6.140 | 6.117 |
| Remove veto | 1.875 | 2.134 |
| Block contact | 6.197 | 6.131 |

With accurate report addresses, replication energy exceeded the rotated
condition in 11 seeds and tied in 53. Hiding reports increased time paired
from 1.54% to 10.07% while lowering energy. Reports appear useful for
avoiding costly encounters in some populations. This does not establish
honest reputations, a general benefit of punishment or sustained collective
prosperity. Reports and links are supplied mechanisms. Their use evolves.

### Reproduce v17

Python 3.10+ and the standard library suffice. Each JSONL row stores final
policies, energy, activity and inherited state per cohort. The audit
replays the simulator and separately reconciles goods and energy daily.

```sh
python3 experiments/institutions_checks.py
python3 experiments/institutions_campaign.py --log initial.jsonl
python3 experiments/institutions_checks.py initial.jsonl 710000
python3 experiments/institutions_campaign.py --holdout --log replica.jsonl
python3 experiments/institutions_checks.py replica.jsonl 720000
```

## v16.0 · When does exchange pay?

**Shared selection favored specialization and reciprocal deliveries. Individual
selection usually favored self-sufficiency.** The experiment supplies the
ability to transfer goods. It assigns no price, profession, currency or
bonus for sending anything.

### Two settlements

Each day each settlement gathers one of two goods. The locally abundant
good yields two units on 80% of days and one otherwise. The other good
always yields one. Local advantages are opposite across the valley. Each
side may independently ship one available unit, paying one energy. Decisions
are simultaneous and unconditional. A meal consumes one of each good for
ten energy, at most once per day. Leftovers persist until season end.

Each randomly initialized policy chooses what to gather and what to send
from its relative stocks and whether anything arrived yesterday. The two
decisions use separate six-entry tables. The only selection measure is
meal energy less freight. Private inventories, two complementary goods and
the pair of partners are built in. There is no mechanism for enforcing
contracts or developing property rights. This tests bilateral transfers
and leaves the emergence of markets and money open.

### Evolution and controls

For 80 rounds, 24 pairs face the same fresh 16-day weather per round.
Each birth samples three candidates. Each policy resamples a random entry
with probability .35. The five matched treatments start from identical
policies. Joint copies both policies from the best pair. Pooled draws
parents separately using pair energy. Individual uses the same separate
draws with each side's own energy. Closed evolves jointly without shipments.
Neutral copies random pairs. Each selection scheme is tested on the first
eight final pairs under eight new 48-day weather sequences per seed.
Inventory starts empty. No selection takes place during evaluation.

| Selection | Initial energy | Replication energy | Local gathering | Opposite goods sent both ways |
|---|---:|---:|---:|---:|
| Joint | 7.33 | 7.29 | 90.97% | 64.96% |
| Pooled | 7.32 | 7.41 | 92.40% | 66.44% |
| Individual | 6.06 | 6.01 | 37.83% | 0.55% |
| Closed, evaluated closed | 6.22 | 6.16 | 37.18% | 0% |
| Neutral | 2.51 | 2.48 | 41.81% | 8.59% |

Energy is per settlement per day. The last two columns use replication
visits and pair-days respectively. The independent unit is the seed.

- **Who gained?** Pooled total energy beat adapted isolation in 60/64
  seeds initially and 59/64 in replication. Both sides individually beat
  their corresponding isolated side in 48/64 and 51/64. Under individual
  selection, both sides beat isolation in only 4/64 and 2/64.
- **Dependence.** In 62/64 pooled replication seeds, each side lost energy
  both when all shipping stopped and when only its partner stopped sending.
  Individual selection met that criterion in 3/64. Dependence alone can
  occur under drift and does not establish mutual gains over adaptation.
- **Disruptions.** Pooled replication energy fell to 2.09 with shipping
  blocked, 4.25 without geographic advantage, 6.16 with daily spoilage
  and 3.77 with delivery memory suppressed. Reassigning partners within
  populations yielded 7.44. Raising freight to five reduced energy to
  4.12. Frozen policies cannot adapt to a new fee.

### Reproduce v16

Python 3.10+ and the standard library suffice. Each JSONL row contains
final policies and all nine interventions per treatment. A separate
implementation replays decisions in local coordinates and checks daily
conservation of both goods, including spoilage and consumption.

```sh
python3 experiments/exchange_checks.py
python3 experiments/exchange_campaign.py --log first.jsonl
python3 experiments/exchange_checks.py first.jsonl 610000
python3 experiments/exchange_campaign.py --holdout --log second.jsonl
python3 experiments/exchange_checks.py second.jsonl 620000
```

## v15.0 · Inherited structures

What survives when the writable registers disappear? In this experiment,
only the positions of loose stones persist. By generation 16, agents
collected food on 81.18% of visits in replication. Resetting the stones
between generations reduced that to 12.38%.

### Physical rules and selection

Twelve sites each have two ledges of equal height (one to four units)
and three stones on the ground. Food replenishes on one fixed random side.
Each generation two siblings alternate over eight distinct random sites.
Each chooses a side from the relative stack heights. Reach is one unit
plus the stones on that side. After a hit, miss or blocked attempt, the
sibling can move one stone among the ground and the two stacks, or leave
them alone. The transfer depends on feedback and the chosen stack height.
A successful transfer costs one energy unit. Food yields ten. A move
can only help a later generation because visits never repeat within one.

Both 15-entry policies start random. Each of 32 families uses its two
policies for ten generations on a common fresh landscape per round.
Offspring take the highest net energy among three random families, with
a 60% chance of resampling one entry. Training lasts 120 rounds. Drift
takes a random parent instead. No reward depends on constructing, writing,
reusing, cooperating or specializing.

### Frozen tests on new landscapes

Each campaign uses 64 independent seeds and eight maps per seed with the
first eight final families, one per map. Unless specified, the same
policies act for 16 generations. Percentages are generation 16 harvests.
Energy totals cover the whole 16-generation run, averaged across maps.

| Condition | Initial | Replication | Replication net energy |
|---|---:|---:|---:|
| Intact | 82.03% | 81.18% | 816.5 |
| Transfers disabled | 12.48% | 12.38% | 155.6 |
| Stones reset each generation | 12.48% | 12.38% | 45.6 |
| Stacks shuffled between sites | 44.70% | 46.51% | 413.0 |
| Heights hidden from policies | 20.90% | 21.85% | 232.9 |
| Reset once before generation 9 | 76.42% | 75.29% | 604.9 |
| Transfers disabled after generation 8 | 78.17% | 77.34% | 801.1 |
| Random family from population each generation | 81.20% | 81.81% | 818.4 |
| Neutral drift | 17.09% | 18.90% | 199.8 |

Intact net energy beat reset, hidden and neutral in all 64 seed averages
in each campaign. After a single reset replication harvest fell to 11.84%
at generation nine before recovering. Maps within seeds share ancestry.

### What the structures did

- **Support.** Across both intact campaigns, 56,624 harvests required
  inherited stones. Of those, 28,604 required placements by two or more
  earlier generations. The independent replay tracks each stone and its
  placement time. It counted 48,688 repeat harvests with the same
  supporting placements at that site and side.
- **Information.** On replication visits to height-one ledges, both sides
  were reachable. Agents chose correctly 15,001 times in 16,283 visits.
  Substituting the equal-height decision on the same visits would yield
  7,965 hits. This isolates the immediate informational value of position.
- **Specialization.** Duplicating the stronger sibling policy (chosen by
  seed totals) matched or beat the pair in 33/64 and 32/64 seeds. There
  is no reliable evidence of a division of labor here.

The simulator supplies movable objects, reach mechanics, separate sibling
policies and selection on family energy. The results show functional reuse
and cumulative placement. They do not demonstrate deliberate teaching,
the invention of new tool types or a sequence of distinct innovations.

### Reproduce v15

Python 3.10+ and its standard library suffice. The audit uses a separate
object representation and the same seeded terrain and schedules.

```sh
python3 experiments/technology_checks.py
python3 experiments/technology_campaign.py --log stones.jsonl
python3 experiments/technology_checks.py stones.jsonl 510000
python3 experiments/technology_campaign.py --holdout --log replica.jsonl
python3 experiments/technology_checks.py replica.jsonl 520000
```

## v14.0 · Cumulative knowledge in public marks

A forager lives long enough to visit six of 32 sites. Can a successor
choose correctly at sites it has never visited? On fresh maps, generation
16 reached **92.54%** in replication. Removing all inherited marks at
generation nine dropped accuracy to 50.09%. Seven generations later it
had recovered to 84.19%.

### What the simulation supplies

Each site has an independent, uniformly random food side that stays fixed
for one map. Each has a public mark with three values (blank, zero, one).
All marks start blank and expire each generation. At every site, a new
forager can transform the old mark into a fresh one. At six randomly
sampled sites it can also forage and use success or failure to write.
The simulator supplies site addresses and free access to every old mark.
One shared table specifies three choices, three unvisited rewrites and
six outcome-dependent writes. All twelve entries start random and can
mutate. No site address or food map is encoded in the table.

This experiment adapts v13's family selection and lookup tables to external
memory. Each of 32 competing genomes controls eight successive foragers
on the same training map. Each birth takes the highest total harvest of
three random candidates, then resamples one entry with probability 0.4.
Training lasts 100 rounds with fresh maps. No reward depends on discovery,
map accuracy, copying or persistence. Drift uses random parent selection.

### Frozen evaluation

Each campaign tests 64 independent evolutionary seeds on eight new maps
each. Each map uses a different one of the first eight final genomes,
without performance filtering. The same genome controls every generation
unless relatives are mixed. Every forager starts without private memory.
Before visits, score its choices at all 32 sites without providing feedback.
The separate harvest metric counts actual visits only.

| Generation 16 map accuracy | Initial | Replication |
|---|---:|---:|
| Intact marks | 92.21% | 92.54% |
| Cleared each generation | 49.25% | 50.09% |
| Marks shuffled among sites | 51.59% | 50.18% |
| Cleared once at generation 9 | 83.81% | 84.19% |
| Random relative each generation | 81.60% | 82.24% |
| Neutral drift | 51.60% | 49.82% |

Replication accuracy rose from 50.09% at birth in generation one to
70.75% at generation four and 84.04% at generation eight. Actual harvest
in the last four generations averaged 91.37% with marks and 49.84% alone.
Intact beat cleared in all 64 paired seed averages in each campaign
(one-sided exact sign test p = 2^-64 each).

An isolated forager with perfect recall **after** six visits expects
(6 + 26/2)/32 = 59.375% on the full map. This is an expectation for
independent hidden sides. An individual can exceed it by chance. Before
visiting, generation 16 exceeded that benchmark on 478/512 initial maps
and 468/512 replication maps.

The audit separately removes each earlier generation's six visits, keeping
its unvisited rewrite rule and all subsequent schedules fixed. On 354/512
initial and 355/512 replication maps, at least two distinct omissions each
reduced the final number correct. This conservative test can miss redundant
contributions. Maps within one evolutionary seed share ancestry.

The result supports cumulative external memory under stable conditions.
The writable medium, fixed addresses and free rewriting make preservation
easy. The experiment leaves open the invention of storage, transmission
through teaching and accumulation of increasingly complex techniques.

### Reproduce v14

Run from the root with Python 3.10+ and its standard library. The logs
record both final populations and generation totals. The audit independently
replays the decision tables using the same terrain generator.

```sh
python3 experiments/inheritance_checks.py
python3 experiments/inheritance_campaign.py --log first.jsonl
python3 experiments/inheritance_checks.py first.jsonl 410000
python3 experiments/inheritance_campaign.py --holdout --log second.jsonl
python3 experiments/inheritance_checks.py second.jsonl 420000
```

## v13.0 · Evolving the learning rule

Can agents adapt to a changing cue and then keep two different conventions
alive after the cue disappears? **Some populations did both under stable
pairing. Daily partner changes disrupted transmission.**

### What evolution can change

The v13 experiment replaces v12's association counter with 30 independent
mutable entries. Six decide where to forage given one private bit and a
mark (zero, one or blank). After success or failure, twelve entries govern
the next memory bit and another twelve govern the outgoing mark. Nothing
ties reading to writing. All entries start random. Every birth resets memory.

Each of 32 genomes gets two identical siblings per season. They visit in
random order, once each per day for 16 days. The resource side is a fair
coin each day. The first sibling sees a natural cue on about three quarters
of days. The cue matches the food side in one season and reverses it in
the other. The second sees only the first sibling's output. Bare patches
omit that initial cue. In both settings, three families compete for each
birth using only their combined harvests across both seasons. Offspring
resample one random entry with probability 0.55. A neutral control chooses
parents at random with the same mutation process.

This is family selection. Related agents benefit from each other's harvests.
The architecture, resource correlations and selection structure are supplied.
There are no points for learning, retention, imitation or signaling.

### Results after 120 generations

Freeze all 32 genomes per world. Starting from blank memory, present both
cue mappings separately, reversing each after day 16 without resetting
memory. Propagate state probabilities across all possible food histories.
Every world has equal weight. The first encounter averages 50% by design.

| Seasonal evolution | Days 9–16 | Reversal day | Days 25–32 | Erase memory | Random feedback |
|---|---:|---:|---:|---:|---:|
| Initial 64 worlds | 75.77% | 24.23% | 67.95% | 50% | 50% |
| Fresh 64 worlds | 69.28% | 30.73% | 63.60% | 50% | 50% |

In replication, bare-patch populations scored 50.83% late and neutral
populations 50.26%. Seasonal evolution beat neutral in 46/64 paired
worlds and bare in 42/62 non-ties (two ties). One-sided exact sign tests
give p = .000309 and .00357 respectively. These tests concern reversal
performance. They do not measure transmission.

### Can a history survive ten replacements?

Give identical starting populations opposite environmental cue mappings
for 24 days. Remove the cue. For each of ten 24-day handoffs, an adult
visits a blank patch first. A newcomer sees only its mark. Retire the
adults and repeat. Reuse the same shuffled genome pool in both histories
with identical weather. Each new cohort starts with zero memory.

Probe each cohort as first visitors on both food sides. Matching outputs
count +1, opposite outputs −1 and blanks zero. Require a positive sum in
one history and a negative sum in the other, aligned to the original cues
at every boundary including the starting cohort. This measures a population
bias and allows weak majorities. The paired histories differ only in their
initial exposure. Cutting all adult marks at handoff five removes every
subsequent difference under the matched schedules.

| Seasonal populations | Opposite initially | All ten handoffs | Daily partner shuffle |
|---|---:|---:|---:|
| Initial | 30/64 | 9/64 | 4/64 |
| Replication | 25/64 | 9/64 | 0/64 |

Founders, bare and neutral populations had zero continuous successes in
both runs. Bare populations still harvested 92.82% in the final replication
handoff. High harvest alone cannot establish that the original meaning
survived. The exploratory daily shuffle changes partners within each
handoff. Its poor replication limits the evidence to stable pairings.
Neither spontaneous invention of the initial cues nor cumulative culture
is established here.

### Reproduce v13

Python 3.10+ and its standard library suffice. Each JSONL row saves the
genomes, response curves and handoff results for one matched seed.
The audit counts cue histories independently and replays both histories
separately, then runs the daily partner shuffle.

```sh
python3 experiments/plasticity_checks.py
python3 experiments/plasticity_campaign.py --log first.jsonl
python3 experiments/plasticity_checks.py first.jsonl 310000
python3 experiments/plasticity_campaign.py --holdout --log second.jsonl
python3 experiments/plasticity_checks.py second.jsonl 320000
```

## v12.0 · Culture without a cultural reward

Two populations can reach the same harvest rate while using opposite
conventions. Cutting contact for one generation erased their differences,
even as harvests recovered. **Accuracy alone misses the loss of history.**

This is a controlled extension of the v11 habitat. Each day a shared
resource changes at random. Twelve residents and twelve newcomers visit
a patch in random order. The first finds no mark. Each visitor chooses a
side, sees success or failure, then leaves one of two marks. After 24 days
the residents retire. Only the newcomers remain to meet the next cohort.
All adoptees start with zero memory. No genes, weights or marks are copied
at birth. The patch clears daily. Turnover is fixed regardless of harvest.

We supplied a learning rule. Each visitor accumulates a signed count of
matches minus mismatches between the incoming mark and the resource side
inferred from its own binary outcome. It reads and writes using this same
association in opposite directions, guessing at ties. Neither mapping has a
preferred sign. This symmetry makes coordination easy. A first observation
can immediately be echoed, so we also tested writing from prior memory.
The mapping and its persistence are measured outcomes. The capacity for
associative learning is built in. There is no reward for agreement, teaching,
retention or intelligence.

### Ten replacements

Each run uses 64 independent pairs per starting condition. Blank founders
interact for 24 days without adults. Evolved founders are 12 unfiltered
donors per world from 500 days of v11 shared-fast evolution. They interact
directly with the first adoptees. Within a pair, both histories subsequently
face identical weather, visit orders and random draws. Only social contact
can carry a difference forward.

| Starting condition | Opposite pairs | Both retained | Both reversed | Other | Final harvest |
|---|---:|---:|---:|---:|---:|
| Blank | 29/64 | 29 | 0 | 0 | 95.78% |
| Blank replication | 33/64 | 33 | 0 | 0 | 95.65% |
| Evolved | 25/64 | 13 | 0 | 12 | 95.79% |
| Evolved replication | 35/64 | 21 | 1 | 13 | 95.68% |

Orientation is the sign of the sum of individual association signs. For
v11 donors use mean change in emitted bit across resource sides at a blank
patch with existing memory, counting silence as zero. Only pairs starting
with opposite nonzero orientations can show the contrast. Other includes
convergence and ties. Harvest averages all newcomer visits in generation
ten across all pairs. The printed one-sided exact sign test compares
retained and reversed pairs conditional on opposite endpoints. It excludes
convergence and ties, so interpret it alongside the full counts.

### Interventions

Across the 62 opposing blank pairs, exchanging three of twelve adults at
generation five preserved both original signs in 62 pairs. Exchanging all
twelve reversed both in 62. Blocking adult marks for that generation made
both populations identical under the matched schedule. Delaying the write
decision until learning from the current visit could no longer influence it
preserved all 62 contrasts (93.19% replication harvest). Independent daily
resources gave 50.56% replication harvest. Randomizing writes gave 49.73%.

These are minimal socially transmitted conventions under an engineered
learning rule. The experiment leaves open whether the rule itself can
evolve or whether knowledge can accumulate across generations.

### Reproduce locally

Python 3.10+ with the standard library. Seeds 210000–210063 and
220000–220063 drive matched schedules. Source seeds are twice each seed
and its successor. The audit checks coverage and replays generations 2–10
from logged first-cohort weights with a second implementation.

```sh
python3 experiments/culture_checks.py
python3 experiments/culture_campaign.py --log culture.jsonl
python3 experiments/culture_checks.py culture.jsonl 210000
python3 experiments/culture_campaign.py --holdout --log replication.jsonl
python3 experiments/culture_checks.py replication.jsonl 220000
```

## v11 · Learning within a lifetime

**Can an agent learn from yesterday's outcome? Can another agent use what it learned?**

Forty-eight random controllers forage in six patches. Each can retain one
private bit and leave a mark that later visitors can read. No agent receives
points for memory, communication, prediction or cooperation. Its energy
changes only through upkeep and harvests.

## v11.1 · Swap the sender

A mark helped most when both agents came from the same world. Swapping
patchmates for other agents from that world changed little. Swapping in
senders from independently evolved worlds brought performance back to chance.

| Evolution regime | Seeds (64 each) | Patchmate | Same world | Foreign | Day 400 | Flipped | Alignment p |
|---|---:|---:|---:|---:|---:|---:|---:|
| Shared daily | 170000–170063 | 60.88% | 60.55% | 49.80% | 61.24% | 39.12% | .0001 |
| Shared daily | 180000–180063 | 61.66% | 61.13% | 49.62% | 60.66% | 38.34% | .0001 |
| Private daily | 170000–170063 | 49.27% | 50.03% | 50.02% | 49.60% | 50.73% | .4904 |
| Private daily | 180000–180063 | 50.89% | 49.58% | 49.63% | 48.77% | 49.11% | .4899 |

Each seed starts both regimes with identical founders. After 500 days of
ordinary v11 evolution, freeze the controllers. Reset both memories and the
patch mark to zero. Let a sender forage once, then let a receiver read the
resulting mark. Test both possible resource values equally, always sharing
the resource in the assay, even for private-world agents. This measures
compatibility in a controlled encounter. It has no effect on evolution.

Average over eligible senders, then receivers with a patchmate, then worlds.
Exclude self within worlds. Foreign pools weight each other world equally.
Day 400 uses earlier same-world senders absent at day 500. Flipped inverts
the patchmate's resulting bit. A blank mark gives exactly 50% by design.

The two exploratory shared groups (16 seeds each starting at 150000 and
160000) were inconclusive (p = .123 and .1542). Before expanding, we chose
a .025 cutoff per shared group. The one-sided test pairs each world's mean
sender response to resource changes with its mean receiver response to mark
changes. It compares the sum of products to 9,999 random permutations of
sender pools across worlds, counting the observed pairing once. This
statistic uses whole populations including self. It tests alignment across
worlds separately from the patchmate percentages.

The results support population-specific signaling. Shared ancestry could
explain the match. The assay cannot establish social learning or intent.

```sh
python3 experiments/crossplay_checks.py
python3 experiments/crossplay.py
python3 experiments/crossplay.py --holdout
python3 experiments/crossplay.py --expanded --log expanded.jsonl
python3 experiments/crossplay.py --expanded --holdout --log replication.jsonl
```

## Start a world

From the repository root with Python 3.10+ and its standard library.

```sh
python3 experiments/runtime.py --rounds 500
python3 experiments/runtime.py --inspect 100
python3 experiments/runtime.py --rounds 0
python3 experiments/runtime.py --regime shared-fast --db signals.sqlite --rounds 500
```

The default is private resources with eight-day blocks in lifetime.sqlite.
The clock prints day, population, births and deaths. Use zero rounds to
continue until extinction or interruption. SQLite commits state and
interaction traces together. Restart with the same options. Choose a new
file when changing seed, climate or turn budget. Inspect a named database
with `--db signals.sqlite --inspect`.

[The v10 ecology](docs/emergence.md) runs with `--regime volatile` or its
other original regimes. [The unified laboratories](docs/unified.md) remain
available with `--guided`. The two ecologies use different controllers.

## What evolves

The [habitat](experiments/lifetime.py) supplies two resources, a private
register and a shared channel. At dawn all patch marks reset to zero.
Agents act once in shuffled order. A controller chooses a resource from
its memory bit and the current mark. Only after committing does it receive
the outcome. Its transition table then chooses its next memory bit and
whether to leave the mark unchanged, write zero or write one.

Each genome has four choice entries and eight transitions. Choice index
is twice memory plus the observed mark. Transition index is twice that
index plus the outcome. The low bit of each transition gives the next
memory, and integer division by two gives 0 for no write, 1 for writing
zero or 2 for writing one. All entries start random. There is no prescribed
update strategy or message meaning.

Upkeep costs three units per day and a successful harvest adds nine.
At 54 units a parent splits its energy with one offspring. With probability
0.35 one genome entry is redrawn. Children begin with blank memory and
usually stay in the parent's patch, with a 5% chance of drawing a patch
afresh. Zero energy kills. Random displacement maintains the cap of 48.

## Experiments

```sh
python3 experiments/lifetime_checks.py
python3 experiments/lifetime_campaign.py --log main.jsonl
python3 experiments/lifetime_audit.py main.jsonl
python3 experiments/lifetime_campaign.py --holdout --log holdout.jsonl
python3 experiments/lifetime_audit.py holdout.jsonl
```

The [campaign](experiments/lifetime_campaign.py) runs 500 days per world.
Four environments share 16 founder seeds per campaign. Main seeds
130000–130015 and replication seeds 140000–140015 give 128 runs.
The rich resource is redrawn independently per individual or per patch,
daily or every eight days. A redraw can repeat the previous value.

Each final population then experiences 96 days of new resource sequences
without births, deaths or mutation. All agents begin each test with blank
memory. The same agents, order and resources are used in each intervention.
The receipt control randomizes feedback after the choice. Muting blocks
all writes. Scrambling substitutes random bits when writes occur.

### Replication harvest success

| Environment | Intact | Erase memory each turn | Random receipt | Mute marks | Scramble marks |
| --- | ---: | ---: | ---: | ---: | ---: |
| Private, eight days | 81.64% | 50.08% | 49.85% | 77.57% | 80.09% |
| Shared, eight days | 62.32% | 44.30% | 43.39% | 53.96% | 58.74% |
| Private, daily | 49.98% | 50.00% | 50.20% | 49.89% | 50.18% |
| Shared, daily | 60.69% | 57.04% | 49.85% | 50.25% | 52.99% |

World means weight each seed equally. Two shared eight-day replication
worlds went extinct and contribute zero in every assay. All other worlds
survived. The [audit](experiments/lifetime_audit.py) reports paired
differences in percentage points with descriptive 95% percentile bootstrap
intervals from 5,000 resamples of worlds. Individuals and kin are correlated.

### What the controls show

* **Lifetime adaptation.** In private eight-day replication worlds, agents
  succeeded on 50.50% of first days and 86.09% of subsequent days. Memory
  erasure cost 31.56 points (28.76–33.49), compared with 32.90 in the main
  run. Private daily resources gave no comparable benefit.
* **Reversal.** In isolation with marks fixed to zero, the diagnostic
  requires tracking either starting resource, missing the first choice
  after a reversal and correcting on the next choice. In the private
  eight-day condition 18 of 768 founders and 444 final agents passed in
  the main campaign. Replication counts were 20 and 443. In all eight
  worlds across both campaigns without a passing founder, passing
  descendants appeared.
* **Functional communication.** With daily shared resources, muting marks
  cost 10.83 points in the main run and 10.44 (5.08–15.79) in replication.
  Scrambling cost 7.70 points in replication. Marks expire daily and an
  agent acts only once per day, so only another agent can use its mark.
  Muting hurt 13 of 16 worlds in each run. Some worlds did worse with
  the channel available.

The results support experience-dependent behavior and information transfer
in a supplied one-bit architecture. They do not establish intentional
teaching, symbolic language, general intelligence or autonomous scientific
theory formation.
