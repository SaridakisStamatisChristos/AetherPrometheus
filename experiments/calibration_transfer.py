"""Branch the same calibrated state into multiple devices without further pulses."""
from collections import Counter
from itertools import product
import sys
from calibration import CHEAP, COUNT, SIZE, TRAIN, NOVEL, step
from calibration_report import load


def exact(g, start, code):
    # All nonempty routes from this post-pulse state, by graph reachability.
    pending = [(g[start][4+x], code[x]) for x in range(4)]
    seen = set()
    while pending:
        state, target = pending.pop()
        if (state, target) in seen:
            continue
        if g[state][9] != target:
            return False
        seen.add((state, target))
        pending.extend((g[state][4+x], target ^ code[x]) for x in range(4))
    return True


def branch(g, code):
    # Split controllers retain exactly the state after the pulse. The route
    # itself cannot influence tomorrow's state in this architecture.
    state = 0
    for _ in range(16):
        state = step(g, state, code, (0,), 0, split=True)[2]
    single = sum(g[g[state][4+x]][9] == code[x] for x in range(4))
    normal = clamp = agree = 0
    for x, y, z in product(range(4), repeat=3):
        a = g[g[g[state][4+x]][4+y]][4+z]
        b = g[g[g[state][4+z]][4+y]][4+x]
        out = g[a][9]
        normal += out == (code[x] ^ code[y] ^ code[z])
        # A final valve forces the outlet, regardless of its incoming port.
        # A calibration pulse from the left cannot distinguish these devices.
        clamp += out == code[z]
        agree += out == g[b][9]
    return single, normal, clamp, agree, exact(g, state, code)


def report(data, base, codes):
    totals = [0]*5
    for seed in range(base, base+COUNT):
        pop = data[seed, "split_low"]["pop"]
        for g, n in Counter(tuple(map(tuple, brain)) for brain in pop).items():
            for code in codes:
                for i, v in enumerate(branch(g, code)):
                    totals[i] += n*v
    denom = COUNT*SIZE*len(codes)
    print(base, "trained" if codes == TRAIN else "withheld",
          [round(v/(denom*d), 6) for v, d in zip(totals, (4, 64, 64, 64, 1))],
          "exact", totals[-1], "of", denom)


if __name__ == "__main__":
    data = load(sys.argv[1])
    print("Single link, three links, clamp, reversed-order agreement, exact")
    for base in CHEAP:
        for codes in (TRAIN, NOVEL):
            report(data, base, codes)
