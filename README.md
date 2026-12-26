# AetherPrometheus · v11.0 · Learning within a lifetime

[![Discovery](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml/badge.svg)](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml)

**Can an agent learn from yesterday's outcome? Can another agent use what it learned?**

Forty-eight random controllers forage in six patches. Each can retain one
private bit and leave a mark that later visitors can read. No agent receives
points for memory, communication, prediction or cooperation. Its energy
changes only through upkeep and harvests.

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
