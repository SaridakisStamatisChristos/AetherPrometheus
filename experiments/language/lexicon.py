"""Learn binary abstractions from partial observations. No simulator imports."""
import json
import sys
from itertools import combinations, permutations
from functools import lru_cache


@lru_cache(None)
def projections(n, axes):
    rest = [i for i in range(n) if i not in axes]
    def pack(x, indices):
        return sum(((x >> i) & 1) << j for j, i in enumerate(indices))
    return [(pack(x, axes), pack(x, rest)) for x in range(1 << n)]


def lookup(rows, n):
    """Smallest complete law in the current vocabulary, up to four terms."""
    for size in range(min(n, 4) + 1):
        for axes in combinations(range(n), size):
            table = [-1] * (1 << size)
            projection = projections(n, axes)
            for x, y in rows.items():
                key = projection[x][0]
                if table[key] not in (-1, y):
                    break
                table[key] = y
            else:
                if -1 not in table:
                    return axes, ''.join(map(str, table))
    return None


def partition(groups):
    """Shared contexts with different answers force opposite concept values."""
    edges = [0] * 8
    for zero, one in groups.values():
        for i in range(8):
            if zero >> i & 1:
                edges[i] |= one
            if one >> i & 1:
                edges[i] |= zero
    # A connected bipartite graph identifies the partition up to renaming.
    labels = {0: 0}
    stack = [0]
    while stack:
        i = stack.pop()
        for j in range(8):
            if not (edges[i] >> j & 1):
                continue
            if j in labels:
                if labels[j] == labels[i]:
                    return None
            else:
                labels[j] = 1 - labels[i]
                stack.append(j)
    if len(labels) == 8:
        return ''.join(str(labels[i]) for i in range(8))


def reductions(rows, n, library):
    for axes in combinations(range(n), 3):
        projection = projections(n, axes)
        groups = {}
        for x, y in rows.items():
            local, rest = projection[x]
            groups.setdefault(rest, [0, 0])[y] |= 1 << local
        learned = partition(groups)
        candidates = [learned] if learned else library
        for word in candidates:
            # Exclude projections and operators that ignore an argument.
            if any(all(word[i] == word[i ^ bit] for i in range(8))
                   for bit in (1, 2, 4)):
                continue
            reduced = {}
            for x, y in rows.items():
                local, rest = projection[x]
                key = 2 * rest + int(word[local])
                if reduced.setdefault(key, y) != y:
                    break
            else:
                yield len(reduced), axes, word, learned is None, reduced


def solve(rows, terms, library, invent):
    n = len(terms)
    law = lookup(rows, n)
    if law:
        axes, table = law
        return {"args": [terms[i] for i in axes], "table": table}
    if not invent or n < 5:
        return None
    # Prefer the largest compression. Backtrack if the root remains incomplete.
    for _, axes, word, borrowed, reduced in sorted(reductions(rows, n, library)):
        concept = {"word": word, "borrowed": borrowed, "args": [terms[i] for i in axes]}
        remaining = [v for i, v in enumerate(terms) if i not in axes]
        tree = solve(reduced, [concept] + remaining, library, invent)
        if tree:
            return tree


def variants(library):
    # Rebinding a definition to different argument orders costs no new probes.
    forms = set()
    for word in library:
        for order in permutations(range(3)):
            forms.add("".join(word[k] for k, _ in projections(3, order)))
    return sorted(forms)


def study(samples, mode, library):
    rows = dict(samples)
    terms = list(range(8))
    # A pair of measurements with the same four inputs and opposite outcomes.
    witness = {}
    conflict = None
    for x, y in samples:
        key = x & 15
        if key in witness and witness[key][1] != y:
            conflict = [witness[key], [x, y]]
            break
        witness[key] = [x, y]
    tree = solve(rows, terms, variants(library) if mode == "transfer" else [], mode != "fixed")
    return {"conflict": conflict, "tree": tree}


if __name__ == "__main__":
    def guard(event, args):
        if event == "open" or event.startswith(("os.", "socket.", "subprocess.", "ctypes.")):
            raise RuntimeError("external access during inference")
    sys.addaudithook(guard)
    for line in sys.stdin:
        print(json.dumps(study(*json.loads(line))), flush=True)
