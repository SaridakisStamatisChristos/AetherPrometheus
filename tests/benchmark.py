"""Measure probe counts over every distinct in-grid behavior, weighted equally."""
from collections import Counter, defaultdict
from random import Random
from statistics import mean
from oracle import generate, score


def depths(rows, order=None, depth=0):
    if len(rows) == 1:
        yield depth
        return
    i = (min(range(49), key=lambda j: score(rows, j))
         if order is None else order[depth])
    groups = defaultdict(list)
    for row in rows:
        groups[row[i]].append(row)
    for group in groups.values():
        yield from depths(group, order, depth+1)


if __name__ == '__main__':
    library = generate()
    active = list(depths(library))
    print('Active histogram', sorted(Counter(active).items()))
    rng = Random(42)
    passive = [d for _ in range(100)
               for d in depths(library, rng.sample(range(49), 49))]
    print('Mean active', mean(active), 'mean shuffled', mean(passive))
    print('Relative reduction', 1-mean(active)/mean(passive))
