"""Cross-check Rust transcripts by constructing sets of value vectors in Python."""
from collections import Counter
from itertools import product
from operator import add, mul, sub
from pathlib import Path
import sys

grid = list(product(range(-3, 4), repeat=2))
outside = sorted(set(product(range(-10, 11), repeat=2)) - set(grid))
worlds = {
    'drift': lambda x, y: x+y,
    'interaction': lambda x, y: x*y+x,
    'radius': lambda x, y: x*x+y*y,
    'distance': lambda x, y: abs(x-y),
    'fold': lambda x, y: x*abs(y-1),
    'alias': lambda x, y: x+y+max(0, abs(x)-3),
}


def generate():
    levels = [set(), {*zip(*grid), (1,)*49, (0,)*49}]
    known = levels[1].copy()
    for cost in range(2, 8):
        new = {tuple(map(abs, a)) for a in levels[-1]}
        for k in range(1, cost-1):
            for a, b, op in product(levels[k], levels[cost-1-k], (add, mul, sub)):
                new.add(tuple(map(op, a, b)))
        levels.append(new - known)
        known.update(new)
    return known


def score(rows, i):
    counts = Counter(row[i] for row in rows).values()
    return max(counts), sum(n*n for n in counts), i


def check():
    library = generate()
    print(len(library), 'signatures')
    transcript = Path(sys.argv[1]).read_text() if len(sys.argv) > 1 else None
    for name, law in worlds.items():
        rows = library
        lines = [name]
        while len(rows) > 1:
            i = min(range(49), key=lambda j: score(rows, j))
            value = law(*grid[i])
            rows = {r for r in rows if r[i] == value}
            lines.append(f'  {grid[i]} -> {value} | {len(rows)} left')
        assert rows == {tuple(law(*p) for p in grid)}
        expected = worlds['drift'] if name == 'alias' else law
        errors = sum(expected(*p) != law(*p) for p in outside)
        print(*lines, errors, sep='\n')
        if transcript is not None:
            block = next(b for b in transcript.split('\n\n') if b.startswith(name+'\n'))
            assert block.startswith('\n'.join(lines)+'\n  candidate ')
            assert block.rstrip().endswith(f'  {errors} errors on {len(outside)} withheld probes')


if __name__ == '__main__':
    check()
