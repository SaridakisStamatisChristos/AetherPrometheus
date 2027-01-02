# AetherPrometheus 39.0 · The emergence of meaning

At time **1,358.38** organism 3943 used signal 5 (△△ in the atlas).
Its originator, 3087, died at 1,148.12. Both 3943 and its listener 3734
were born after that death. The signal had passed through eleven copies.
The listener's context predicted a consenting peer with an empty wallet.
With the signal it predicted a consenting token holder, correctly, and
its willingness to transact changed.

This was the longest gap among willingness changes in the first audited
world, selected after the run. [Lineage evidence](lexicon_lineage.txt)
records 1,849 uses across nonoverlapping lives from 258 originators in
that world, including 97 changes in willingness.

## What the simulator supplies

The [v38 institutions](POLITY.md), reproduction, movement, mortality,
energy costs, tools and stores continue. The new channel replaces the
one-bit peer report for determining willingness. The legacy message
counters still describe the old calculation. Use the v39 counters here.
There is no bonus for speech, prediction, agreement or transmission.
Communication itself costs no energy.

The speaker knows two facts at an encounter, whether it would consent
and whether it holds a token. These four combinations are the possible
referents. The simulator lets the listener observe both after its response
has been fixed, even if a trade fails. This reliable reveal and the ability
to index experience by referent are substantial built-in scaffolding.

- **Production.** Each newborn begins with empty associations and no
  dictionary. Talk, imitation, query and response masks are inherited,
  with a 25% chance of one random bit mutating. The first time a speaker
  needs a missing signal it samples one of 16 forms uniformly. Collisions
  are allowed. The two displayed glyphs are a rendering of an atomic
  identifier. There is no syntax or compositional grammar.
- **Interpretation.** The listener estimates the most frequent revealed
  state in its own prior encounters with the same mark-match flag, positive
  memory flag and own token status. A signal invokes its learned counts
  for that form, retaining the contextual prediction on a tie or no evidence.
  Remaining ties select the lowest index. A missing prediction counts as
  a miss. A response mask maps the estimate to a bit used in the existing
  willingness table. A flip compares the same encounter using context alone.
- **Clarification.** Depending on the listener's query mask, disagreement
  with context or fewer than two observations can trigger a request. A
  speaker with a previous form for this state supplies that alternative.
  The listener pools its two count vectors for this decision. Only the
  primary form is stored after reveal. Requests and replies are programmed
  affordances. The changing vocabulary and outcomes are measured.
- **Transmission.** After a reveal, eligible listeners imitate a different
  form with probability 1/3 and retain the old one as an alternative. One
  in eight utterances leaves the form and revealed state at the site for
  up to 64 units or until overwritten. A listener samples another's trace
  with probability 1/4. These examples allow learning from dead speakers.
  Provenance and counters are passive. Reproduction never copies a lexicon.

## Experimental design

Two panels of 24 seeds start at 291000 and 292000. Every world runs to
4,096 and full worlds continue to 16,384. The 384 trajectories include
these treatments, numbered from zero in command-line order.

| Mode | Change |
|---|---|
| 0 | All channels enabled |
| 1 | Original v38 report, with state equivalence tested |
| 2 | Silence, retaining the contextual predictor |
| 3 | Suppress word learning and imitation, retain context |
| 4 | Independent random received forms, retaining speech timing within an encounter |
| 5 | Disable clarification |
| 6 | Remove site traces |
| 7 | Disable imitation, retain association learning |

At 2,048 each full world also forks into four matched histories. Keep
everything, erase listener word counts, rotate those counts one form, or
erase active and previous production forms. All retain context, traces
and random generator states. Subsequent trajectories can diverge.
The report checks exact control replay at overlapping sample times.
Early effects use the first four time units after intervention.

## Evidence and limits

[Campaign report](lexicon_results.txt) · [Event audit](lexicon_audit.txt)

Across 3,152,374 primary signals by time 4,096, context alone predicted
41.28% correctly and the final estimate achieved 55.50%. The pooled
difference includes filling in missing context. Within-world gains averaged
14.51 and 14.34 percentage points in the two panels. All 48 gains exceeded
their randomized counterparts. Rotating interpretations immediately reduced
mean gains by 7.29 and 6.97 points. The signal changed willingness 168,886
times. A changed vote need not produce a transfer.

Clarifications corrected 11,317 errors and introduced 5,151. Disabling
clarification for a whole trajectory did not consistently reduce prediction
gain. The immediate comparisons and the divergent trajectories ask different
questions. There was also no consistent trade advantage over silence.
All 48 full populations survived the long run.

The audit reconstructs context predictions from earlier encounters in
the event stream. On first heard signals for ordered speaker/listener
pairs with an existing context prediction, full-mode gains averaged 3.89
and 4.01 points. These listeners may have seen site traces. A first
signal does not require the pair to have never interacted silently.
Compared with randomized forms, the new-pair gains were 1.70 and 1.73
percentage points higher (19 of 24 and 22 of 24 positive differences).
This control matters because even random forms can pool observations
across sparse contexts, and whether a speaker signals can itself be informative.

A separate observer fits a fixed decoder on speaking events before 2,048,
using quadrant, visible context and form. It tests on later events through
4,096, falling back to regional context for unseen keys. Adding the form
reduced average held-out accuracy by 2.11 and 1.46 points. Decoders from
the opposite quadrant had no consistent disadvantage. The findings support
short-lived learned associations. Stable regional languages, intentional
dialogue and open-ended semantics remain unproven.

Comparisons use whole worlds and two-sided exact sign tests excluding
ties. They are exploratory, with no multiple-comparison correction.
Speech itself is selective. The noise control can alter later behavior
and speaking opportunities. No claim of independent individual events
or general fitness improvement follows.

## Run locally

From the repository root with Bash, g++ supporting C++17, GNU coreutils
and Python 3, run the complete workflow or inspect one world.

```sh
bash experiments/lexicon_suite.sh
python3 experiments/lexicon_browser.py  # requires google-chrome
g++ -std=c++17 -O3 experiments/lexicon.cpp -o lexicon
./lexicon run 0 291000 2048 world.save
./lexicon run 0 291000 4096 world.save
./lexicon trace 0 291000 4096 ledger39.csv > speech39.csv
```

Open signal-atlas.html from the **signal-atlas** Actions artifact offline.
Scrub each world's timeline, compare regions and inspect all four forks.
The first frame shows cumulative history up to that sample. Later frames
show interval counts.

The headerless census starts with seed, mode and time, then the fields
listed in the report from living to revised, then counts indexed by
quadrant, form and revealed state (4 × 16 × 4). State equals consent
plus twice token presence. Branch rows prepend intervention ID.
Speech rows contain hundredth-unit time, patch, speaker, listener, context,
form, reply, prior, first estimate, final estimate, reveal, willingness
flip, origin and copy depth. Minus one indicates absent signals or
estimates. The accompanying v38 ledger supplies births and deaths.
