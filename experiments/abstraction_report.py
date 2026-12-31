"""Seed-level diagnostics, including a reference program outside evolution."""
from collections import Counter
from math import comb
from statistics import mean
import sys
from abstraction_replay import ARMS, DAYS, SIZE, CODES, load, simulate, worlds

# Pulse each symbol in turn. Use register 1 as a cyclic address, register 2
# as the route accumulator and a shared subroutine to clear the accumulator.
SCANNER = [
    [0, 3, 10, 13],
    [1, 0, 1, 1, 0], [3, 0, 7, 2, 0], [0, 0, 0, 2, 0],
    [6, 1, 6, 4, 0], [3, 1, 7, 5, 0], [4, 4, 4, 6, 0],
    [7, 1, 4, 8, 7], [4, 1, 0, 8, 0], [8, 0, 0, 2, 9],
    [4, 2, 0, 14, 0],
    [5, 3, 6, 11, 0], [2, 2, 3, 2, 0], [0, 0, 0, 2, 0],
    [1, 0, 2, 8, 0], [9, 0, 0, 2, 0],
]


def challenge(program, mode):
    # Same 16-day prefix across mappings. Restart from birth for each fork.
    # Subtract prefix meals to isolate the final choice with no reward input.
    correct = []
    for code in CODES:
        device = [(int(x), 1-int(x)) for x in code]
        days = [(device, [i%4], int(code[i%4])) for i in range(16)]
        arm = 6 if mode == 2 else 0
        prefix = simulate(program, mode, days, arm)[1]
        hits = 0
        for x in range(4):
            branch = days+[(device, [x], int(code[x]))]
            hits += simulate(program, mode, branch, arm)[1]-prefix
        correct.append(hits)
    return sum(correct[:4]), sum(correct[4:]), int(sum(correct) == 24)


def contrast(label, values):
    wins = sum(d > 0 for d in values)
    losses = sum(d < 0 for d in values)
    n = wins+losses
    tail = sum(comb(n, k) for k in range(min(wins, losses)+1))
    print(label, round(mean(values), 6), "wins", wins, "losses", losses,
          "ties", len(values)-n, "two-sided p", min(1, 2*tail/2**n))


def net(r, arm):
    return r["scores"][arm][2]/(4*SIZE*DAYS)


def report(rows, mode):
    arm = 6 if mode == 2 else 0
    print("Design", mode, "first seed", rows[0]["seed"])
    for a, name in enumerate(ARMS):
        stats = [mean(r["scores"][a][i] for r in rows)/(SIZE*DAYS) for i in range(6)]
        stats[2] /= 4
        print(name, *(round(x, 6) for x in stats))
    for a in (4, 5, 6, 7, 8):
        if mode != 2:
            contrast("energy vs "+ARMS[a], [net(r, arm)-net(r, a) for r in rows])
    counts = Counter(tuple(map(tuple, g)) for r in rows for g in r["pop"])
    tally = [0]*3
    for g, n in counts.items():
        for i, v in enumerate(challenge(g, mode)):
            tally[i] += n*v
    print("binding familiar, withheld, perfect", round(tally[0]/(16*24*SIZE), 6),
          round(tally[1]/(8*24*SIZE), 6), tally[2], "of", 24*SIZE)
    if mode in (0, 4):
        for a in range(4):
            result = [simulate(SCANNER, 0, worlds(r["seed"], a), a) for r in rows]
            print("scanner", ARMS[a], round(mean(x[1] for x in result)/DAYS, 6),
                  round(mean(x[2] for x in result)/(4*DAYS), 6))


if __name__ == "__main__":
    data = load(sys.argv[1])
    assert challenge(SCANNER, 0) == (16, 8, 1)
    assert simulate(SCANNER, 0, worlds(161000, 0), 0)[3:5] == (256, 512)
    print("Pulses, accuracy, energy, writes, calls, edge changes per day")
    for start in (0, 24):
        groups = [data[i+start:i+start+24] for i in range(0, 240, 48)]
        for mode, group in enumerate(groups):
            report(group, mode)
        for a, b in ((0, 1), (0, 2), (4, 3)):
            contrast(f"energy {a} vs {b}", [net(x, 0)-net(y, 6 if b == 2 else 0)
                                            for x, y in zip(groups[a], groups[b])])
