"""Individual selection in a valley with optional social actions."""
from random import Random

from exchange import LIMITS as ECONOMY, slot

N = 12
ROUNDS = 80
# v16 policy, consent by (private history, public report), then
# renewal, report (silent/0/1) and sanction by receipt (none/local/import).
LIMITS = ECONOMY + [2]*9 + [2]*3 + [3]*3 + [2]*3
MODES = ("full", "peace", "random", "closed")


def schedule(key, days):
    rng = Random(key)
    for _ in range(days):
        yield (rng.sample(range(0, N, 2), N//2),
               rng.sample(range(1, N, 2), N//2),
               [rng.randrange(5) != 0 for _ in range(N)])


def match(pop, left, right, links, history, reports, arm):
    partners = [-1]*N
    if arm == "closed":
        return partners
    if arm not in ("random", "unlink"):
        partners = links.copy()
    free = iter(j for j in right if partners[j] == -1)
    for i in left:
        if partners[i] != -1:
            continue
        j = next(free)
        if arm not in ("random", "accept"):
            def agrees(a, b):
                private = 0 if arm == "forget" else history[a][b]
                public = 0 if arm == "mute" else reports[b]
                return pop[a][12 + 3*private + public]
            if not (agrees(i, j) and agrees(j, i)):
                continue
        partners[i], partners[j] = j, i
    return partners


def season(pop, days, arm="full", legacy=None, audit=None):
    if legacy is None or arm == "reset":
        links, reports = [-1]*N, [0]*N
    else:
        links, reports = map(list, legacy)
    history = [[0]*N for _ in pop]
    arrived = [0]*N
    stocks = [[0, 0] for _ in pop]
    energy = [0]*N
    stats = [0]*6  # meals, shipments, mutual opposite, active, renewed, sanctions
    for left, right, rain in days:
        visible = reports[2:]+reports[:2] if arm == "mislabel" else reports
        peers = match(pop, left, right, links, history, visible, arm)
        parcels = [-1]*N
        for i, g in enumerate(pop):
            home = i % 2
            s = stocks[i]
            resource = home ^ g[slot(s, home, arrived[i])]
            s[resource] += 1 + int(home == resource and rain[i])
            code = g[6 + slot(s, home, arrived[i])]
            if peers[i] >= 0 and code:
                good = home ^ (code-1)
                if s[good]:
                    s[good] -= 1
                    parcels[i] = good
                    energy[i] -= 1
                    stats[1] += 1
        keep = [False]*N
        penalties = [0]*N
        for i, j in enumerate(peers):
            arrived[i] = 0
            if j < 0:
                continue
            stats[3] += 1
            g = pop[i]
            incoming = parcels[j]
            outcome = 0
            if incoming >= 0:
                stocks[i][incoming] += 1
                arrived[i] = 1
                outcome = 1 + (incoming ^ (i%2))
                stats[2] += int(parcels[i] >= 0 and parcels[i] != incoming)
            history[i][j] = 1 + arrived[i]
            keep[i] = g[21+outcome]
            report = g[24+outcome]
            if report:
                reports[j] = report
            if arm not in ("random", "peace") and g[27+outcome]:
                energy[i] -= 1
                energy[j] -= 3
                penalties[i] = 1
                stats[5] += 1
        links = [-1]*N
        for i, j in enumerate(peers):
            if j >= 0 and keep[i] and keep[j] and arm not in ("random", "unlink"):
                links[i] = j
                stats[4] += 1
            if min(stocks[i]):
                stocks[i][0] -= 1
                stocks[i][1] -= 1
                energy[i] += 10
                stats[0] += 1
        if audit:
            audit(peers, parcels, penalties, stocks, energy, rain, links)
    return energy, stats, (links, reports)


def evolve(seed, mode):
    rng = Random(f"towns/{seed}")
    pop = [[rng.randrange(n) for n in LIMITS] for _ in range(N)]
    legacy = None
    for t in range(ROUNDS):
        scores, _, legacy = season(pop, schedule(f"year/{seed}/{t}", 16), mode, legacy)
        children = []
        for i in range(N):
            candidates = [2*rng.randrange(N//2)+i%2 for _ in range(3)]
            g = pop[max(candidates, key=scores.__getitem__)].copy()
            if rng.random() < .5:
                k = rng.randrange(len(g))
                g[k] = rng.randrange(LIMITS[k])
            children.append(g)
        pop = children
    return pop
