"""Independent daily stock-flow accounting and intervention checks."""
import json
import sys
import unittest

from exchange import LIMITS, MODES, POP, climate, season
from exchange_campaign import ARMS, DAYS, TRIALS


class Checks(unittest.TestCase):
    def test_one_way(self):
        giver = [0]*6 + [1]*6
        receiver = [0]*12
        self.assertEqual(season([giver, receiver], [(True, True)]),
                         dict(energy=[-1, 10], meals=[0, 1], sent=[1, 0],
                              local=[1, 1], opposite=0, stock=[[1, 0], [0, 1]]))

    def test_no_forwarding_before_delivery(self):
        pair = [[0]*6 + [1]*6, [0]*6 + [2]*6]
        self.assertEqual(season(pair, [(False, False)])["sent"], [1, 0])

    def test_cost(self):
        pair = [[0]*6 + [1]*6]*2
        days = [(True, True)]*3
        self.assertEqual(season(pair, days)["energy"], [27, 27])
        self.assertEqual(season(pair, days, "expensive")["energy"], [15, 15])


def replay(pair, days, arm):
    # Each ledger uses local/import order, opposite to the other ledger.
    balances = [[0, 0], [0, 0]]
    produced = [0, 0]
    wasted = [0, 0]
    meals = [0, 0]
    sent = [0, 0]
    local = [0, 0]
    previous = [None, None]
    opposite = 0
    for rain in days:
        outgoing = [None, None]
        for i, g in enumerate(pair):
            s = balances[i]
            if arm == "perish":
                wasted[i] += s[0]
                wasted[1-i] += s[1]
                s[:] = [0, 0]
            offset = 3 if previous[1-i] is not None and arm != "forget" else 0
            choice = g[offset + (0 if s[0] < s[1] else 2 if s[0] > s[1] else 1)]
            units = 2 if choice == 0 and rain[i] and arm != "flat" else 1
            local[i] += choice == 0
            produced[(choice+i)%2] += units
            s[choice] += units
            code = g[6+offset+(0 if s[0] < s[1] else 2 if s[0] > s[1] else 1)]
            if code and s[code-1] and arm not in ("closed", "block"+str(i)):
                outgoing[i] = code-1
                sent[i] += 1
                s[code-1] -= 1
        opposite += outgoing[0] is not None and outgoing[0] == outgoing[1]
        previous = outgoing
        for i, s in enumerate(balances):
            parcel = outgoing[1-i]
            if parcel is not None:
                s[1-parcel] += 1
            if s[0] and s[1]:
                meals[i] += 1
                s[0] -= 1
                s[1] -= 1
            assert min(s) >= 0
        for i in range(2):
            assert produced[i] == wasted[i]+sum(meals)+balances[i][0]+balances[1-i][1]
    return dict(energy=[10*meals[i]-sent[i]*(5 if arm == "expensive" else 1)
                        for i in range(2)], meals=meals, sent=sent, local=local,
                opposite=opposite, stock=[balances[0], balances[1][::-1]])


def audit(path, base):
    with open(path) as log:
        rows = list(map(json.loads, log))
    assert [r["seed"] for r in rows] == list(range(base, base+64))
    for row in rows:
        for mode in MODES:
            pop = row[mode]["policies"]
            trials = row[mode]["trials"]
            assert len(pop) == POP and len(trials) == TRIALS
            for pair in pop:
                assert len(pair) == 2
                for g in pair:
                    assert len(g) == len(LIMITS)
                    assert all(0 <= v < n for v, n in zip(g, LIMITS))
            for i, trial in enumerate(trials):
                days = climate(f"valley-test/{row['seed']}/{i}", DAYS)
                assert set(trial) == set(ARMS)
                for arm in ARMS:
                    j = (i+1)%TRIALS if arm == "rematch" else i
                    assert trial[arm] == replay([pop[i][0], pop[j][1]], days, arm)
    print("Verified", len(rows)*len(MODES)*TRIALS*len(ARMS), "seasons")


if __name__ == "__main__":
    if len(sys.argv) == 3:
        audit(sys.argv[1], int(sys.argv[2]))
    else:
        unittest.main()
