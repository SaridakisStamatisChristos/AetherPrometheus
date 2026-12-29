"""Finite regional resources, individual energy budgets and overlapping lives."""
from random import Random

from exchange import LIMITS as ECONOMY, slot

DAYS = 240
CONTACT = 60
CAP = 8
PRESSURES = (0, 25, 50, 75, 100)
ARMS = ("open", "closed", "border", "dry", "calm", "embargo", "ramp")
# v16 harvest and dispatch, then move (stay, local, across),
# invest by inventory imbalance and inherited productive aptitude.
LIMITS = ECONOMY + [3]*3 + [2]*3 + [2]


def founder(uid, rng):
    return dict(id=uid, origin=uid//12, place=uid//6, energy=48, age=0,
                goods=[0, 0], receipt=0, g=[rng.randrange(n) for n in LIMITS])


def totals(agents, fields):
    return [sum(a["goods"][k] for a in agents)+sum(f[k] for f in fields)
            for k in (0, 1)] + [sum(a["energy"] for a in agents)]


def simulate(seed, pressure, arm, check=None):
    if arm not in ARMS or pressure not in PRESSURES:
        raise ValueError((pressure, arm))
    people = []
    for side in range(2):
        rng = Random(f"settlers/{seed}/{side}")
        people.extend(founder(i, rng) for i in range(side*12, side*12+12))
    uid = len(people)
    fields = [[12, 12] for _ in range(4)]
    works = [0]*4
    records = []
    for day in range(DAYS):
        stress = pressure*day//(DAYS-1) if arm == "ramp" else pressure
        rng = Random(f"actors/{seed}/{day}")
        sky = Random(f"sky/{seed}/{day}")
        before = totals(people, fields) if check else None
        flow = [0, 0]
        start = len(people)
        moves = builds = shipments = swaps = meals = deaths = births = shocks = 0
        for p, field in enumerate(fields):
            if day and day % 20 == 0:
                works[p] = max(0, works[p]-1)
            disaster = sky.randrange(50) == 0 and arm != "calm"
            if disaster:
                works[p] = 0
                shocks += 1
            for k in range(2):
                old = field[k]
                wet = (day//15+p//2)%2 == 0
                growth = (7 if wet else 5) if k == p%2 else (4 if wet else 3)
                # Same random thresholds at every pressure. Marginal crops
                # lose more regeneration than the native crop.
                cutoff = stress if k != p%2 else stress//2
                gain = sum(sky.randrange(100) >= cutoff for _ in range(growth))
                field[k] = 0 if disaster else min(16, old+gain+works[p])
                flow[k] += field[k]-old
        rng.shuffle(people)
        counts = [0]*4
        for a in people:
            counts[a["place"]] += 1
        groups = [[] for _ in fields]
        for a in people:
            p, g, s = a["place"], a["g"], a["goods"]
            home = p%2
            move = g[12+slot(s, home, 0)]
            if move and (move == 1 or (day >= CONTACT and arm != "border")):
                dest = p ^ move
                if counts[dest] < CAP:
                    counts[p] -= 1
                    counts[dest] += 1
                    a["place"] = p = dest
                    moves += 1
                    a["energy"] -= 2
            groups[p].append(a)
            home = p%2
            k = home ^ g[slot(s, home, a["receipt"])]
            take = min(fields[p][k], 1+int(k == g[-1]))
            fields[p][k] -= take
            s[k] += take
            if arm != "dry" and works[p] < 2 and g[15+slot(s, home, 0)]:
                works[p] += 1
                builds += 1
                a["energy"] -= 4

        def send(a):
            p, g, s = a["place"]%2, a["g"], a["goods"]
            action = g[6+slot(s, p, a["receipt"])]
            if action:
                good = p ^ (action-1)
                if s[good]:
                    s[good] -= 1
                    a["energy"] -= 1
                    return good
            return None

        incoming = {}
        if arm != "closed" and not (arm == "embargo" and day >= DAYS//2):
            for left, right in ((0, 1), (2, 3)):
                for a, b in zip(groups[left], groups[right]):
                    x, y = send(a), send(b)
                    if x is not None:
                        incoming[b["id"]] = x
                    if y is not None:
                        incoming[a["id"]] = y
                    swaps += int(x is not None and y is not None and x != y)
        shipments = len(incoming)
        survivors = []
        for a in people:
            s = a["goods"]
            item = incoming.get(a["id"])
            a["receipt"] = int(item is not None)
            if item is not None:
                s[item] += 1
            if min(s):
                meals += 1
                s[0] -= 1
                s[1] -= 1
                a["energy"] += 10
            a["energy"] -= 4
            a["age"] += 1
            if a["energy"] <= 0 or a["age"] >= 64:
                deaths += 1
                counts[a["place"]] -= 1
                for k in (0, 1):
                    flow[k] -= s[k]
            else:
                survivors.append(a)
        # Reproduction uses only the parent's own accumulated energy.
        children = []
        for a in survivors:
            p = a["place"]
            if a["energy"] >= 64 and counts[p] < CAP:
                child = dict(a, id=uid, energy=32, age=0, receipt=0,
                             goods=[0, 0], g=a["g"].copy())
                a["energy"] -= 32
                if rng.random() < .5:
                    k = rng.randrange(len(LIMITS))
                    child["g"][k] = rng.randrange(LIMITS[k])
                counts[p] += 1
                children.append(child)
                births += 1
                uid += 1
        if check:
            lost = sum(a["energy"] for a in people if a["age"] >= 64 or a["energy"] <= 0)
            delta = [v-meals for v in flow] + [10*meals-4*start-2*moves-4*builds-shipments-lost]
            check(before, delta, survivors+children, fields, counts, works)
        people = survivors+children
        records.append([len(people), meals, shipments, swaps, moves, builds, births,
                        deaths, shocks, sum(a["origin"] for a in people),
                        sum(a["origin"] != a["place"]//2 for a in people)])
        if not people:
            records.extend([[0]*11 for _ in range(DAYS-day-1)])
            break
    return records
