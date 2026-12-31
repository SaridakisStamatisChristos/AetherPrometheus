"""Independent lifetime interpreter and within-genome interventions."""
import json
from multiprocessing import Pool
import sys
from abstraction_replay import CODES

UNIT = 128
THRESHOLD = 5*UNIT*64
MODES = ("develop", "fixed", "single", "no-contact", "one-type", "no-meal",
         "free", "flexible", "neutral")
LATE = (0, 1, 7, 8)
MAPS = [tuple(map(int, c)) for c in CODES]


def play(dna, mode, seq, code, arm="", record=None):
    # Each record holds type, private bit, incoming site, age, prior output.
    cells = {i: [0, 0, (i-1)%4 if mode == 1 else None, 0, 0]
             for i in range(4 if mode in (1, 7) else 1)}
    prev = None
    net = 0
    for t, x in enumerate(seq):
        if arm == "wipe":
            for c in cells.values():
                c[1] = 0
        founder = cells[0]
        g = dna[founder[0]]
        a = 0 if arm == "silent" else g[6]
        signal = code[(a-1)%4] ^ (a > 4) if a else 0
        if x not in cells and mode != 2 and arm != "block":
            if (g[2] >> (2*founder[1]+signal)) & 1:
                cells[x] = [*founder[:2], None, 0, 0]
        site = x if x in cells else 0
        c = cells[site]
        g = dna[c[0]]
        msg = cells[c[2]][1] if c[2] is not None and arm != "mute" else 0
        if msg:
            c[3] = 0
        choice = (g[0] >> (c[1]+10*signal+4*msg)) & 1
        c[4] = choice
        if mode not in (1, 3) and prev is not None and prev not in (site, c[2]):
            if (g[3] >> (2*cells[prev][4]+choice)) & 1:
                c[2:4] = prev, 0
        prev = site
        hit = int(choice == code[x])
        net += 1280*hit-32*bool(a)-2*len(cells)
        for obj in cells.values():
            if obj[2] is not None:
                net -= 1
                obj[3] += 1
                if mode != 1 and arm != "no-prune" and obj[3] > 1+dna[obj[0]][5]:
                    obj[2] = None
        food = 0 if mode == 5 or arm == "blind" else hit
        c[1] = (g[1] >> (c[1]+6*choice+8*food)) & 1
        if mode not in (1, 4) and arm != "lock" and (g[4] >> (2*c[1]+food)) & 1:
            c[0] = (c[0]+1)%3
        if record is not None:
            record.append([t+1,x,site,choice,hit,len(cells),c[0],c[1],msg,net])
    return net


def audit(row):
    seed, mode, gen = (row[k] for k in ("seed", "design", "generation"))
    seqs = row["orders"]
    assert len(seqs) == 2 and all(sorted(p) == sorted(list(range(4))*16) for p in seqs)
    assert len(row["agents"]) == 64
    blocked = [0]*5
    checked = 0
    for i, agent in enumerate(row["agents"]):
        dna, scores, stress = agent[:3], agent[3], agent[6]
        assert len(scores) == 12
        assert (min(scores) > THRESHOLD) == (stress is not None)
        checked += 1
        assert scores == [play(dna, mode, p, c) for p in seqs for c in MAPS], (seed, mode, gen, i)
        for j, arm in enumerate(("silent", "wipe")):
            assert agent[4+j] == sum(play(dna, mode, p, c, arm) for p in seqs for c in MAPS[4:])
        if stress is not None and mode == 0:
            for j, arm in enumerate(("block", "mute", "lock", "blind", "no-prune")):
                blocked[j] += all(play(dna, mode, p, c, arm) > THRESHOLD for p in seqs for c in MAPS)
    return (seed, mode, gen, checked, *blocked)


def load(path):
    with open(path) as log:
        rows = list(map(json.loads, log))
    assert [(r["design"], r["seed"], r["generation"]) for r in rows] == [
        (m, b+i, t) for m in range(9) for shard in range(4) for b in (191000,192000)
        for i in range(shard,24,4) for t in ((0,120,1000) if m in LATE else (0,120))]
    return rows


if __name__ == "__main__":
    with Pool(4) as pool:
        for summary in pool.imap(audit, load(sys.argv[1])):
            print(*summary, sep=",")
