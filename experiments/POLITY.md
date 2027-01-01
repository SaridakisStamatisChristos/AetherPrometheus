# AetherPrometheus 38.0 · Can a rule outlive its writers?

**Yes, under a narrow operational definition.** Across 48 worlds through time
4,096 we saw 4,145 store decisions in 42 worlds under a posted rule that

- had at least two distinct writers on that patch,
- was copied by another organism after its original author died,
- still governed access after every writer to date had died.

In **2,723 decisions across 38 worlds**, replacing the local check with
the v37 access check on the same parcel and claimant would change the
answer. This is a one-decision counterfactual. The two panels did not show
a consistent increase in sharing relative to worlds without posts.
All 48 full populations survived through 16,384.

[Independent event audit](polity_audit.txt) · [Paired results](polity_results.txt) · [Simulator](polity.cpp)

## What is built in?

The v37 event queue, physical landscape, stores, resource metabolism,
mortality, construction, transport and tool inheritance continue running.
No objective scores group size, agreement, longevity of a rule, circulation,
repayment or social organization. Posting and issuance consume energy.
The simulator supplies a vocabulary and automatically applies an active
post to store draws. Enforcement itself is programmed. Which rules get
posted, spread, overlap and persist is open. No polity, territory,
government type, roles or required trajectory is initialized.

Each newborn starts with a fresh random mark and truth table. It inherits
four dispositions (write, read, report and token acceptance), with a 1/4
chance of one bit flipping. For reading and writing the two inputs are
energy at least 192 and multiple occupants. An enabled read samples with
probability 1/4 and an enabled write with 1/16. Writing costs six.
A matching write refreshes the record. A different mark or table replaces
it. Weather removes posts older than 128 units since the last write.

## Twelve questions and the limits of the measurements

1. **Collective access and territory.** A public rule can admit or exclude
   claimants. The bit index sums 1 for matching mark, 2 for a positive
   memory of the owner and 4 for own goods. Co-signing and contiguous
   identical posts are proxies for common claims and boundaries.
2. **Conventions.** A read can replace both affiliation and the entire
   eight-bit decision table. No table is preferred. A convention can spread
   without genetic descent.
3. **Recognition and reputation.** Each individual remembers one peer
   and whether the last interaction transferred anything. This is local
   experience with a very short memory.
4. **Credit.** Consenting peers can move 24 energy into a single open
   obligation. Later repayment is voluntary. Debts lapse after 32 units,
   on debtor death or when the creditor is found dead. Of 568,999 loans,
   141,873 had been repaid by the cutoff. Open loans remain censored.
5. **Exchange media.** Issuing a token costs five. A holder can offer it
   for 16 energy to a willing peer with a compatible acceptance mask.
   The quote is fixed. There is no redemption or nutrition. Of 129,953
   tokens, 16,760 reached at least three distinct holders. Circulation
   alone cannot establish monetary value or spontaneous price formation.
6. **Coalitions.** Same-mark transactions add edges to the v37 graph
   alongside ordinary interactions. Components of three or more living
   participants are observed every 32 units. Links confer no power.
7. **Disputes.** On refusal, bit 7 of the post and bit 6 of the claimant
   allow referral to the first eligible third party. Its table combines
   shared claimant mark, recognition and shared public mark. There were
   2,031 referrals and 1,012 reversals.
8. **Information and deception.** A peer can signal one bit based on
   energy and mark match. The recipient combines match, positive memory
   and report. The peer uses the claimant's energy in its own consent
   decision. Signal errors measure mismatches with the energy threshold.
   Neither mismatches nor changed willingness establish intent.
9. **Institutional inheritance.** The audit reconstructs posts from
   publication until expiry or replacement and tracks actual writer deaths.
   At patch 82 in seed 281000, mark 0 and table 199 lasted from 3510.54
   through a permitted draw at 3775.76 by organism 13851.
10. **Turnover, fragmentation and reconstruction.** At 128-unit samples
    we count changes between consecutive leading codes occupying at least
    15 patches each (first encountered breaks ties). A connected region of
    three or more splits if surviving sites fall into separate components.
    Rejoining requires sites from two previously separated pieces in one
    later component of that code. Recurrence may be independent reinvention.
    These are spatial changes. They cannot establish political revolution.
11. **History.** At 2,048 each saved world branches into untouched, erased,
    spatially permuted and bit-complemented posts. Other state is identical,
    including both organism memory and random streams. By 4,096 erased
    branches had 5,508 occupied patches, but only three exact nonempty
    matches with their controls across 6,912 sites. Random draws diverge
    after interventions. Low agreement can also arise from ordinary
    stochastic divergence.
12. **Competing arrangements.** On a wrapping 12 by 12 grid, four-neighbor
    regions of at least three identical posts with distinct tables coexisted
    in every long world at some point. Coexistence does not prove that
    configurations are societies or that one outcompetes another.

## Reproduce from the repository root

Run `bash experiments/polity_suite.sh` with Bash, g++17, GNU coreutils and
Python 3. Use `python3 experiments/polity_browser.py` with Chrome for interface
checks. Open institution-atlas.html offline from the **institution-atlas**
Actions artifact. It includes every long trajectory and its four forks.
Choose a seed and history, scrub time, then inspect the local truth table.

```sh
g++ -std=c++17 -O3 experiments/polity.cpp -o polity
./polity run 0 281000 2048 world.save
./polity run 0 281000 4096 world.save
./polity trace 0 281000 4096 >ledger38.csv
```

The two 24-seed panels begin at 281000 and 282000. Modes 0–7 are full,
v37, no posts, no memory, no loans, no tokens, no reports and no referral.
All run to 4,096 with full mode continuing to 16,384. Tests check v37
state equivalence, checkpoint identity, invalid resumes, energy and custody
balances, exact control replays and raw file hashes. Each paired comparison
uses one total of non-owner withdrawals per world. Two-sided sign tests
omit ties and are exploratory without multiplicity correction.

CSV fields in order (no header). Branch rows prepend treatment 0–3.

```
seed mode time living births deaths held_tokens open_debts writes copies
post_author_copies replacements co_signatures permits refusals referrals
reversals recognized loans repaid lapsed issued transfers later_nonissuer_transfers
retired reports mismatches signal_flips memory_flips same_mark_transactions
max_hops groups formed dissolved shared swaps [144 row-major codes]
```

Code zero is empty, otherwise 1 + 256 × mark + rule. Event rows carry
time in hundredths, event, actor, counterpart, patch and two payloads.
B/D denote birth/death, W/A/E write/adopt/expire, P/J access/referral,
L/R/F lend/repay/lapse and I/T issue/transfer. P stores final permission
and v37 fallback permission. The [auditor](polity_audit.py) checks every
full trace to 4,096 against the corresponding census and retains seed
281000 in the artifact. The last tuple in each audit row describes the
oldest qualifying decision in that seed.
