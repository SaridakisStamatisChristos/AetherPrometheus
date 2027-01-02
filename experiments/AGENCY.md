# AetherPrometheus 41.0 · What keeps an organism pursuing a destination?

[Simulation](agency.cpp) · [Paired results](agency_results.txt) · [Replay](agency_audit.txt) · [Previous world](THOUGHT.md)

## Main finding

Across **3,499 matched intentions**, 1,912 reached their destination with
goal-directed steering and 614 did so when steering was disabled. Among the
876 with negative historical energy estimates, 419 and 179 reached it
respectively. The latter group had 217 and 225 survivors at the end of the
32-unit observation window.

The steering advantage on arrival was positive in every world. Survival
at 32 units was mixed, with paired mean differences of +4.01 and −0.85
percentage points in the two panels. Active worlds had fewer births than
v40 in 34 of 48 comparisons. A general fitness benefit is unsupported.

This is evidence that the controller can sustain a destination choice in
spite of a poor prior outcome. Survival-independent motives remain an open
question. Choices can depend on food, opportunity, proximity, social contact,
inherited dispositions and the supplied policy. Energy changes can include
metabolism, transactions, reproduction and contact with other organisms.

All 48 active populations survived through 16,384. By 4,096 the active
arm had 4,602,380 starts, 4,177,620 arrivals and 68,579 dual completions.
Participants completed 249,947 pairs of probes. Only 9,481 arrivals took
eight or more decisions. Many targets are easy returns to nearby places.

The horizon follow-up produced 1,166,672 goals for places never previously
observed by the individual. Of those, 895,402 ended in arrival, including
70,534 after at least eight decisions. Removing the novelty preference
and extrapolation left 42,787 such arrivals, including 242 after at least
eight decisions. Peer proposals can still introduce an unfamiliar place.
The increase reflects the explicit extrapolation opportunity and choice
rule. It does not show that curiosity developed spontaneously.

## Ten mechanisms and boundaries

The continuous [v40 integrated model](THOUGHT.md) still produces the upstream
command, including its inherited pattern target. Newborns inherit a ten-bit
disposition with a one-in-four chance of a single bit flipping. They start
with empty personal histories. Agency computations are free. The simulator
never issues energy, offspring or survival credits for intention, discovery,
joint action or completion. Ordinary movement still costs energy. The body
can decline a proposal. Its actually issued command is credited in the
next v40 forecast update.

1. **Preferences.** Each organism tracks up to twelve patches with a
   circular replacement policy. Between observations it associates the
   clipped energy change with the previous patch, smoothing it with a
   quarter-weight update. Active features of the previous scene gain or
   lose one unit of preference, bounded at ±12. Scores combine this
   history, scene affinity and distance. The valuation algorithm and
   sensory features are supplied.
2. **Goal generation.** The individual can choose another remembered patch
   above its inherited threshold, adopt a peer's destination or leave the
   upstream controller in charge. The horizon variant extrapolates an
   experienced displacement to a patch outside current memory. Its true
   resources and lifetime visitation flags are unavailable to selection.
3. **Intermediate objectives.** A remembered intermediate patch on a
   shortest path may be selected. Ties favor familiar patches near the
   midpoint. The waypoint is discarded on arrival, and the final goal
   remains active. This hierarchy has one intermediate level.
4. **Plans over time.** Goals persist between actions and are checked at
   the next observation. Steering reduces wrapped Manhattan distance to
   the current waypoint or target. A death before confirmation ends a
   goal as a death. Long episodes require at least eight decisions.
5. **Exploration.** A heritable flag enables a preference for less visited
   patches. An exploratory follow-up also allows extrapolated destinations.
   Novelty is an explicit choice heuristic. Its expression and outcomes
   vary. No evolutionary reward measures novelty.
6. **Expectations.** The patch estimate is recorded at commitment. The
   observer measures energy loss and shortfall against this estimate.
   One-step history and whole-trip changes have different horizons, so
   shortfall is descriptive. No emotion is inferred.
7. **Self-model.** Direction-specific confidence accumulates successful
   and blocked proposals, saturating at ±8. It resolves competing
   distance-reducing steps. Only realized movement updates confidence.
8. **Collaboration.** A willing initiator with an active destination and
   a willing local follower with no active goal can form a pair. A follower
   can reject negative remembered outcomes. Both must separately arrive
   after agreement for a dual completion. No individual can join a second
   pair during the same goal. Co-arrival at different times qualifies.
   This mechanism measures coordinated travel, not shared intent.
9. **Abandonment.** Failure to improve the best distance for a heritable
   three to ten observations can terminate a plan. The last abandoned
   target is remembered for measuring reselection. Choosing a replacement
   can occur immediately.
10. **Experimentation.** Eligible organisms sometimes issue a randomly
    ordered stay or move proposal and wait for the same eight-bit scene
    before trying the opposite. After both outcomes they can use the
    higher energy change to revise later commands. The comparison is
    local, not a controlled causal experiment. Actual movements can fail
    and unobserved conditions can change.

## Campaign

Two panels begin at seeds 311000 and 312000, each with 24 worlds. All
16 treatments run to 4,096. Mode 0 continues to 16,384. This gives
768 trajectories. Modes 12–15 were added after seeing how often the first
world returned to a nearby destination. They are exploratory and reuse
the same seeds. The unit of statistical comparison is the world. Exact
two-sided sign tests omit ties and are unadjusted for multiple testing.

| Mode | Treatment |
|---|---|
| 0 | All personal, social and trial mechanisms |
| 1 | Original v40 integrated trajectory |
| 2 | Record goals but execute upstream commands, with no probes |
| 3 | Random remembered destination, bypassing score threshold |
| 4 | No learned patch or feature values |
| 5 | No novelty preference |
| 6 | Direct routes without waypoints |
| 7 | Ignore learned directional confidence |
| 8 | No shared destinations |
| 9 | Continue despite lack of progress |
| 10 | No paired probes |
| 11 | No destination selection, probes remain available |
| 12 | Extend experienced paths to propose unfamiliar destinations |
| 13 | Disable both extrapolation and novelty |
| 14 | Extrapolation without learned energy preferences |
| 15 | Record horizon goals and retain upstream actions without probes |

At 2,048 each of the 48 full worlds branches four ways. Keep everything,
erase episodic and feature memory, invert directional confidence, or
clear trial state and intermediate waypoints. The control must exactly
match the original trajectory at shared census times. These 192 branches
preserve existing final destinations.

The second intervention saves 48 worlds at four times from 512 to 2,048
and runs two 32-unit continuations per snapshot, 384 branches in total.
Each pair starts from identical state and random streams. One disables
goal-directed steering throughout the world, retaining probe logic.
We follow only the first termination of each initially active goal whose
owner has not yet arrived. Unfinished goals count as misses. Survival is
measured separately at the end of the window. Counts pool observations,
which can include the same organism at different snapshots. Tests compare
paired world rates. Interactions and subsequent choices can diverge.
The geometric mirror in the ordinary census is a descriptive check only,
since the episode stops on arrival at the chosen destination.

## Replay and data

Run from the root with Bash, g++ supporting C++17, GNU coreutils and Python 3.

```sh
bash experiments/agency_suite.sh
python3 experiments/agency_browser.py  # requires google-chrome
g++ -std=c++17 -O3 experiments/agency.cpp -o agency
./agency run 12 311000 2048 world.save
./agency run 12 311000 4096 world.save
./agency trace 0 311000 4096 ledger41.csv > intentions41.csv 2> census41.csv
```

Open agency-atlas.html offline from the **agency-atlas** Actions artifact.
The top chart spans all worlds and treatments. The bottom replay is fixed
to seed 311000 through 4,096. It shows the longest eligible example in
each category, with ties resolved by first observation.

The [event auditor](agency_audit.py) tracks births, deaths, agreements,
commands, clipped trial outcomes and termination reasons. The focal trace
contains 121,653 starts, 114,878 confirmed arrivals, 2,192 abandonments,
4,539 deaths during pursuit and 44 pending intentions. Of the arrivals,
85,505 followed one decision and only 65 took at least eight. The longest
confirmed trip lasted twelve decisions. Organism 7266 reached patch 60
via patch 71 and lost 157 energy units during that trip.

The CSV census contains seed, mode, time, living, births, moves, trades,
pending, starts, arrivals, abandonments, deaths in pursuit, distinct mirror
cases, goal first, mirror first, long arrivals, distant arrivals (range ≥3),
arrivals via waypoint, loss, shortfall, paired arrivals, dual completions,
movement proposals, blocked proposals, completed probes, waypoints passed,
new memory entries, distant starts, negative expectations, reselections,
waypoints chosen, offers, acceptances, novelty selection changes, pursuit
steps, confidence changes to direction, waypoint changes to direction,
probes initiated, second commands, probe policy overrides, decisions,
command changes, late pursuit steps, and joint pursuit steps. Horizon rows
append eight counts for destinations never previously observed by the
individual at a decision point. These are starts, arrivals, abandonments,
deaths, long arrivals, loss, distant arrivals and arrivals via waypoint.

Branch rows prepend treatment ID. Paired rows contain seed, snapshot,
suppression flag, individual, position, goal, elapsed steps, estimated
change, joint status, first outcome (0 pending, 1 reached, 2 abandoned,
3 dead) and survival. Trace timestamps are hundredths. The event codes
B, D, G, E, A and T denote birth, death, goal, termination, command and
completed probe. See the auditor for the event-specific fields.
