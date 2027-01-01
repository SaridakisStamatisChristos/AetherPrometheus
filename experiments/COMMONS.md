# The emergence of civilization

**One patch kept serving successive populations for 672 time units.**
All 15 visitors in the first window were dead before the final
window. There were 69 withdrawals from other organisms' deposits
over that period. The store was still in use.

Open the **settlement-atlas** artifact from the latest successful
[Discovery run](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml).
Extract the archive and open settlement-atlas.html locally. It starts
at patch 44 in world 271017. Click the map for cargo routes and stocks.
Change scenarios to compare the same world with two droughts.

[Results](commons_results.txt) · [Event audit](commons_audit.txt) ·
[Simulator](commons.cpp) · [Analysis](commons_report.py)

## How much emerged?

Forty-five of 48 extended worlds met our working settlement criterion
at least once. Only three had qualifying sites at the final census.
The site above was selected for the longest observed run. During
21 consecutive windows from time 7,456 through 8,128, it met the
criterion every time. The audit reconstructed visits and goods
transactions separately from the simulator's settlement counters.

The criterion measures persistent use of infrastructure. It cannot
establish residence, government, collective intent or civilization.
A building may even have been rebuilt during a window. None of the
observation counters affects reserves, reproduction or inheritance.

| Extended campaign through time 16,384 | Count |
|---|---:|
| Worlds still populated | 48 |
| Construction actions | 528,188 |
| Additions by a different builder than the preceding one | 296,652 |
| Deposits away from the gathering patch | 106,859 |
| Withdrawals of someone else's deposit | 68,196 |
| Such withdrawals after the depositor died | 40,777 |
| Blocked withdrawals | 20,149 |
| Bilateral cargo swaps | 41,059 |
| Observed group formations / dissolutions | 1,749 / 1,737 |

Of 62,147 deceased organisms completing at least six recorded work
actions, 47,516 concentrated at least 75% of them in one category.
The counts include 19,576 builders, 21,759 gatherers, 2,433 depositors
and 3,748 traders. This is measured specialization among qualifying
individuals. It does not show coordinated division of labor.

## Ten mechanisms and measurements

1. **Sites.** Each patch can hold a store with up to eight levels and
   two portions per level. A successful build, deposit or withdrawal
   sets a remembered location. A heritable rule can orient the body
   toward it depending on whether the organism carries goods. The
   cellular vote still controls movement.
2. **Contention.** A six-tick claim restricts withdrawals to matching
   v33 markers for eight time units. A new claim can displace an old
   one. The store is last-in first-out.
3. **Specialization.** Organisms inherit a mutable 16-entry table
   indexed by cargo, infrastructure, stock and reserve level. There
   are no assigned occupations. Available actions include waiting,
   building, gathering, depositing, withdrawing, claiming, consuming
   and offering a swap.
4. **Exchange.** A gathered portion leaves the patch and costs three
   ticks. A body can carry one portion. Two co-located organisms can
   exchange unlike portions if both policies select exchange.
   Eating converts a portion at the inherited affinity. The atlas
   draws routes from original collection point to deposit point.
5. **Collective construction.** Each level costs 20 energy ticks.
   Different builders can add to a store. Decay removes a level every
   128 time units and destroys surplus stock. Death destroys cargo.
   A separate goods ledger reconciles every portion.
6. **Dependence.** Matched interventions block access to stored goods
   or disable the external routing-tool interface while preserving
   personal circuits. Neither intervention produced a consistent
   population loss in both panels.
7. **Intergenerational continuity.** V36 tools persist outside genomes.
   In the featured world, 399,073 of 453,434 tool uses occurred in
   organisms born after the maker died. No direct teaching is assumed.
8. **Groups.** Every 32 time units we connect living participants in
   swaps and depositor–recipient pairs from that window. Connected
   components of three or more form groups. A component with no
   shared member in the preceding window counts as a formation.
   The converse counts as dissolution. Splits and mergers can
   therefore change the number of groups without a matching event.
   A settlement requires a store at the census, two organisms each
   visiting at least twice, and at least one cross-individual draw
   in each of three consecutive windows.
9. **Collapse.** We branch each world at 2,048. Drought clears exposed
   food at each weather update for 12 or 48 units. Stored and carried
   goods persist. Extinct worlds receive no replacements.
10. **Recovery.** We measure population, transaction flow and reuse
    of physical tools. A revival is a use after 2,096 of an existing
    ground object previously used at or before 2,048 with no use in
    between. It does not imply recognition of its history.

## Matched histories

| Branch | Population halved | Recovered among those | Alive at 3,072 |
|---|---:|---:|---:|
| Undisturbed | 0 | — | 48 |
| Short drought | 47 | 46 | 48 |
| Short drought, stores locked | 48 | 46 | 48 |
| Short drought, tools disabled | 48 | 46 | 47 |
| Prolonged drought | 48 | 0 | 0 |

Collapse means a census at 2,060, 2,080, 2,096 or 2,112 reached half
the starting population or less. Recovery means reaching at least
80% of starting size at 3,072. The short drought branch saw 628
tool revivals in 35 worlds. The undisturbed branch saw 270 in 22.
The prolonged drought left all worlds empty by 2,112.

Population recovery and economic activity diverged. Among 43 worlds
with positive prior flow, short drought cut the rate of shared draws
plus swaps by at least half in 31. Only nine of those regained 80%
of their prior rate. The reference interval is 512–2,048, the early
interval 2,048–2,112 and the late interval 2,560–3,072. The short
early window is noisy. Even undisturbed histories registered 26
declines and ten recoveries. These counts do not attribute every
decline to drought.

## Reproduce

From the repository root with Bash, g++ (C++17), Python 3 and sha256sum

```bash
bash experiments/commons_suite.sh
g++ -std=c++17 -O3 experiments/commons.cpp -o /tmp/commons
/tmp/commons run 0 271017 2048 local.state
/tmp/commons run 0 271017 16384 local.state
/tmp/commons trace 0 271017 16384 tools.csv > history.csv
/tmp/commons view 0 271017 3072 1 > drought.csv
```

Run resumes trusted local checkpoints. Trace and view replay from
the seed. The two panels use seeds 271000–271023 and 272000–272023.
Each world is a replicate. Modes 0–5 are full, v36 baseline, deposit
only at the original gathering patch, owner-only withdrawals without
swaps, no external tools, and no store-directed movement. All run
through time 4,096. Full worlds continue to 16,384.

View treatments 0–6 follow the five table rows, then tools disabled
without drought and stores locked without drought. Each branch
preserves the same state through 2,048. Locking blocks deposits
and draws. Tool disabling bypasses the v36 routing interface including
manufacture. Other environmental modifications continue. Paired
two-sided sign tests exclude ties and are exploratory without
multiplicity correction.

The artifact includes commons.csv and shocks.csv in [report field
order](commons_report.py), the featured world's chronicle.csv,
technology37.csv and routes37.json. The [ledger reader](commons_audit.py)
defines the event columns. Time in event files is in hundredths,
and route rows give the ending window index, origin, destination
and number of portions. The atlas shows sampled states and can
miss events between censuses.
