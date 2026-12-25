"""Blind induction of conditional revisions to a previously proposed law."""
import json
from random import Random
import sys


def predict(tree, x):
    if type(tree) is int:
        return (x >> tree) & 1
    index = 0
    for term in reversed(tree["args"]):
        index = 2 * index + predict(term, x)
    return int(tree.get("word", tree.get("table"))[index])


def matches(guard, x):
    mask, value = guard
    return (x & mask) == value


def induce(residual):
    """Cover contradictions by short conjunctions consistent with all observations."""
    left = {x for x in residual if residual[x]}
    negatives = [x for x in residual if not residual[x]]
    guards = []
    while left:
        if len(guards) == 4:
            return None
        anchor = min(left)
        # A negative differing in one bit forces that bit into this clause.
        required = 0
        for x in negatives:
            diff = anchor ^ x
            if diff.bit_count() == 1:
                required |= diff
        candidates = []
        for mask in range(256):
            if mask & required != required:
                continue
            value = anchor & mask
            if any(x & mask == value for x in negatives):
                continue
            covered = {x for x in left if x & mask == value}
            candidates.append((-len(covered), mask.bit_count(), mask, value, covered))
        _, _, mask, value, covered = min(candidates)
        guards.append([mask, value])
        left -= covered
    return guards


def probe(residual, remaining):
    """Test local invariance, then try to falsify extrapolation at a far corner."""
    for x, different in residual.items():
        if different:
            for bit in range(8):
                neighbor = x ^ (1 << bit)
                if neighbor not in residual:
                    return neighbor
            break
    guards = induce(residual)
    if guards:
        for guard in guards:
            anchor = next(x for x, y in residual.items() if y and matches(guard, x))
            for bit in range(8):
                neighbor = anchor ^ (1 << bit)
                if neighbor not in residual:
                    return neighbor
            corner = anchor ^ (255 ^ guard[0])
            if corner not in residual:
                return corner
    return remaining[0]


def study(tree, previous, mode, budget, read):
    residual = {x: y ^ predict(tree, x) for x, y in previous}
    remaining = [x for x in range(256) if x not in residual]
    Random(6001).shuffle(remaining)
    for _ in range(budget):
        x = probe(residual, remaining) if mode == "active" else remaining[0]
        remaining.remove(x)
        residual[x] = read(x) ^ predict(tree, x)
    return {"guards": induce(residual), "exceptions": [x for x in residual if residual[x]]}


if __name__ == "__main__":
    def guard(event, args):
        if event == "open" or event.startswith(("os.", "socket.", "subprocess.", "ctypes.")):
            raise RuntimeError("external access during inference")

    def read(x):
        print(json.dumps({"probe": x}), flush=True)
        return json.loads(input())

    sys.addaudithook(guard)
    for line in sys.stdin:
        print(json.dumps(study(*json.loads(line), read)), flush=True)
