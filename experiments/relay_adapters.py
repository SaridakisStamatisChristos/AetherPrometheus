"""Frozen transfer to modular wiring and a changed sensor convention."""
import sys
from collections import Counter
from itertools import product
from statistics import mean
from relay import BASES, COUNT, SIZE, run
from relay_report import load


def modules():
    # Physical two-port modules. Equal pin orientations preserve the side.
    # Each link uses opposite initial pin conventions in the two assemblies.
    for links in product(range(2), repeat=5):
        a = tuple(bit for link in links for bit in (0, link))
        b = tuple(bit for link in links for bit in (1, 1-link))
        for x, driver in product(range(2), repeat=2):
            end = driver
            for link in links:
                if link:
                    end = 1-end
            yield x, driver, links, a, b, end


CASES = list(modules())


def measure(pop):
    scores = [0]*5
    for g, n in Counter(tuple(map(tuple, g)) for g in pop).items():
        for x, d, route, a, b, end in CASES:
            direct, first, second, reversed_sensor = [
                run(g, x, d, p)[1] for p in (route, a, b, tuple(1-i for i in route))]
            for i, hit in enumerate((direct == end, first == end, second == end,
                                     first == second, reversed_sensor == end)):
                scores[i] += n*hit
    return [s/(SIZE*len(CASES)) for s in scores]


if __name__ == "__main__":
    data = load(sys.argv[1])
    print("Direct, assembly A, assembly B, agreement, reversed sensor")
    for base in BASES:
        rows = [measure(data[base+i, "variable"]["pop"]) for i in range(COUNT)]
        print(base, [round(mean(col), 6) for col in zip(*rows)])
