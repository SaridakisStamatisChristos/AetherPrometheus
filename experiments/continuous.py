"""One continuous ecology. No group score, scheduled training or reseeding."""
from random import Random

from exchange import slot
from institutions import LIMITS as SOCIAL
from technology import MOVES

CAP = 6
ARMS = ("society", "silent", "amnesia", "bare", "isolation", "anonymous", "sealed", "reset")
# v17 policy, movement, irrigation, aptitude, construction by yield,
# then independent choice flips and transitions by private bit and public mark.
LIMITS = SOCIAL + [3]*3 + [2]*3 + [2] + [7]*3 + [2]*6 + [2]*12 + [3]*12


def resident(uid, seat, g, origin, depth=0):
    return dict(id=uid, seat=seat, g=g, origin=origin, depth=depth, age=0,
                goods=[0, 0], energy=32, memory=0, receipt=0, history={})


def founders(seed):
    people = []
    for p in range(4):
        rng = Random(f"settlement/{seed}/{p}")
        for i in range(4):
            g = [rng.randrange(n) for n in LIMITS]
            people.append(resident(len(people), CAP*p+i, g, p//2))
    return dict(agents=people, uid=len(people), fields=[[12, 12] for _ in range(4)],
                works=[0]*4, stones=[[0, 0, 3] for _ in range(4)],
                signals=[[2, -1] for _ in range(4)], reports=[0]*24, links=[-1]*24)


def balance(state):
    people = state["agents"]
    return [sum(a["goods"][k] for a in people)+sum(f[k] for f in state["fields"])
            for k in (0, 1)] + [sum(a["energy"] for a in people)]


def advance(state, seed, day, regime="society", budget=24, audit=False):
    if regime not in ARMS or budget < 24:
        raise ValueError("society requires a recognized regime and at least 24 turns")
    people = state["agents"]
    if audit:
        before = balance(state)
    rng = Random(f"visits/{seed}/{day}")
    sky = Random(f"fields/{seed}/{day}")
    fields, works, rocks = state["fields"], state["works"], state["stones"]
    marks, reports, links = state["signals"], state["reports"], state["links"]
    flow = [0, 0]
    for p, f in enumerate(fields):
        storm = sky.randrange(60) == 0
        if storm:
            rocks[p] = [0, 0, 3]
            marks[p] = [2, -1]
            works[p] = 0
        elif day % 20 == 0:
            works[p] = max(0, works[p]-1)
        for k in range(2):
            growth = 3 + 2*(k == p%2) + ((day//15+p//2)%2) + sky.randrange(3)
            new = 0 if storm else min(16, f[k]+growth+works[p])
            flow[k] += new-f[k]
            f[k] = new
    rng.shuffle(people)
    seats = {a["seat"]: a for a in people}
    living = {a["id"] for a in people}
    groups = [[] for _ in fields]
    moves = builds = placements = reads = support = 0
    for a in people:
        seat, g, s = a["seat"], a["g"], a["goods"]
        p = seat//CAP
        move = g[30+slot(s, p%2, 0)]
        if move and regime != "sealed" and (move == 1 or day > 60):
            target = p ^ move
            vacant = [i for i in range(target*CAP, (target+1)*CAP) if i not in seats]
            if vacant:
                del seats[seat]
                seat = a["seat"] = rng.choice(vacant)
                seats[seat] = a
                p = target
                a["energy"] -= 2
                moves += 1
        groups[p].append(seat)
        mark, writer = marks[p]
        reads += int(mark != 2 and writer not in living)
        index = 3*a["memory"] + mark
        k = p%2 ^ g[slot(s, p%2, a["receipt"])] ^ g[40+index]
        pile = rocks[p]
        capacity = 1 + (g[36] == k) + (pile[k] >= 2)
        take = min(capacity, fields[p][k])
        support += int(take > 1+(g[36] == k))
        fields[p][k] -= take
        s[k] += take
        outcome = 2*index + int(take >= 2)
        a["memory"] = 0 if regime == "amnesia" else g[46+outcome]
        if regime != "silent":
            marks[p] = [g[58+outcome], a["id"]]
        if regime != "bare":
            transfer = MOVES[g[37+min(take, 2)]]
            if transfer:
                src, dst = (v if v == 2 else v ^ k for v in transfer)
                if pile[src]:
                    pile[src] -= 1
                    pile[dst] += 1
                    placements += 1
                    a["energy"] -= 1
            if works[p] < 2 and g[33+slot(s, p%2, 0)]:
                works[p] += 1
                builds += 1
                a["energy"] -= 4

    def agrees(i, j):
        a = seats[i]
        return a["g"][12+3*a["history"].get(str(seats[j]["id"]), 0)+reports[j]]

    pairs = []
    if regime != "isolation":
        for p in (0, 2):
            left, right = groups[p], groups[p+1]
            pairs.extend((i, links[i]) for i in left if links[i] in right)
            free = zip([i for i in left if links[i] not in right],
                       [j for j in right if links[j] not in left])
            for i, j in free:
                if regime == "anonymous" or (agrees(i, j) and agrees(j, i)):
                    pairs.append((i, j))
    state["links"] = [-1]*24
    sent = sanctions = mutual = 0
    for i, j in pairs:
        parcels = []
        for address in (i, j):
            a = seats[address]
            h = address//CAP%2
            code = a["g"][6+slot(a["goods"], h, a["receipt"])]
            good = h ^ (code-1)
            if code and a["goods"][good]:
                a["goods"][good] -= 1
                a["energy"] -= 1
                sent += 1
                parcels.append(good)
            else:
                parcels.append(-1)
        mutual += int(set(parcels) == {0, 1})
        renew = True
        for u, v, item in ((i, j, parcels[1]), (j, i, parcels[0])):
            a, b = seats[u], seats[v]
            g = a["g"]
            received = int(item >= 0)
            if received:
                a["goods"][item] += 1
                a["incoming"] = 1
            if regime == "anonymous":
                continue
            a["history"][str(b["id"])] = 1+received
            status = 0 if not received else 1+(item ^ (u//CAP%2))
            renew &= g[21+status]
            reports[v] = g[24+status] or reports[v]
            if g[27+status]:
                a["energy"] -= 1
                b["energy"] -= 3
                sanctions += 1
        if renew and regime != "anonymous":
            state["links"][i], state["links"][j] = j, i
    survivors = []
    meals = lost = 0
    for a in people:
        a["receipt"] = a.pop("incoming", 0)
        if min(a["goods"]):
            a["goods"][0] -= 1
            a["goods"][1] -= 1
            a["energy"] += 10
            meals += 1
        a["age"] += 1
        a["energy"] -= 3
        if a["energy"] <= 0 or a["age"] >= 32:
            lost += a["energy"]
            del seats[a["seat"]]
            for k in (0, 1):
                flow[k] -= a["goods"][k]
        else:
            survivors.append(a)
    children = []
    for a in survivors:
        if a["energy"] < 56:
            continue
        base = a["seat"]//CAP*CAP
        vacant = [i for i in range(base, base+CAP) if i not in seats]
        if vacant:
            g = a["g"].copy()
            if rng.random() < .5:
                k = rng.randrange(len(g))
                g[k] = rng.randrange(LIMITS[k])
            child = resident(state["uid"], rng.choice(vacant), g, a["origin"], a["depth"]+1)
            state["uid"] += 1
            a["energy"] -= 32
            seats[child["seat"]] = child
            children.append(child)
    state["agents"] = survivors+children
    if regime == "reset":
        state.update(reports=[0]*24, links=[-1]*24, signals=[[2, -1] for _ in fields],
                     works=[0]*4, stones=[[0, 0, 3] for _ in fields])
    if audit:
        after = balance(state)
        cost = 3*len(people)+2*moves+4*builds+placements+sent+4*sanctions
        assert after == [before[k]+flow[k]-meals for k in (0, 1)]+[before[2]+10*meals-cost-lost]
        assert len(seats) == len(state["agents"]) <= 24
        assert all(min(r) >= 0 and sum(r) == 3 for r in rocks)
        assert all(j < 0 or state["links"][j] == i for i, j in enumerate(state["links"]))
    return dict(age=day, population=len(seats), births=len(children), deaths=len(people)-len(survivors),
                meals=meals, moves=moves, placements=placements, builds=builds, support=support,
                inherited_reads=reads, pairs=len(pairs), shipments=sent, mutual=mutual,
                sanctions=sanctions, depth=max((a["depth"] for a in seats.values()), default=0),
                east=sum(a["origin"] for a in seats.values()), costs={"turns": len(people)})
