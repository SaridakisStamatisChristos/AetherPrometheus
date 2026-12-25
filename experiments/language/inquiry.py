"""Competing partial laws and experimental design inside the blind observer."""
from random import Random

if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent))

from lexicon import projections, reductions, variants


def hypotheses(rows, library):
    """Enumerate two successive ternary definitions with a partial four-bit root."""
    terms = list(range(8))
    for _, axes, word, prior, reduced in reductions(rows, 8, library):
        first = {"word": word, "args": list(axes), "borrowed": prior}
        rest = [first] + [i for i in terms if i not in axes]
        for _, inner, other, inherited, final in reductions(reduced, 6, library):
            second = {"word": other, "args": [rest[i] for i in inner], "borrowed": inherited}
            args = [second] + [t for i, t in enumerate(rest) if i not in inner]
            keys = bytes(encode(encode(x, 8, axes, word), 6, inner, other)
                         for x in range(256))
            yield keys, args, final


def encode(x, n, axes, word):
    local, rest = projections(n, axes)[x]
    return 2 * rest + int(word[local])


def committee(rows, library):
    # Equivalent predictions receive only one vote. Keep a representative tree.
    members = {}
    for keys, args, table in hypotheses(rows, library):
        unknown = {}
        signature = bytes(table[k] if k in table else unknown.setdefault(k, len(unknown) + 2)
                          for k in keys)
        members.setdefault(signature, (keys, args, table))
    return list(members.values())


def select(members, unseen):
    """Unknown root entries split their vote evenly."""
    if len(members) == 1:
        keys, _, table = members[0]
        return next((x for x in unseen if keys[x] not in table), unseen[0])
    if not members:
        return unseen[0]

    def score(x):
        votes = [table.get(keys[x]) for keys, _, table in members]
        yes, no = votes.count(1), votes.count(0)
        return -abs(yes - no), min(yes, no)
    return max(unseen, key=score)


def revise(members, x, y):
    survivors = []
    for keys, args, table in members:
        if table.setdefault(keys[x], y) == y:
            survivors.append((keys, args, table))
    return survivors


def conclusion(members):
    laws = {}
    for keys, args, table in members:
        if len(table) == 16:
            signature = bytes(table[k] for k in keys)
            laws.setdefault(signature, {"args": args,
                "table": "".join(str(table[i]) for i in range(16))})
    if not laws:
        return None, "incomplete"
    tree = next(iter(laws.values()))
    if len(laws) > 1:
        return tree, "disputed"
    if any(len(table) < 16 for _, _, table in members):
        return tree, "partial"
    return tree, "consensus"


def investigate(samples, prior, policy, budget, read):
    rows = dict(samples)
    library = variants(prior)
    unseen = [x for x in range(256) if x not in rows]
    Random(501).shuffle(unseen)
    members = committee(rows, library)
    initial = len(members)
    first, _ = conclusion(members)
    for step in range(budget):
        if step == budget // 2:
            members = committee(rows, library)
        x = select(members, unseen) if policy == "active" else unseen[0]
        unseen.remove(x)
        before = len(members)
        y = read(x, before)
        rows[x] = y
        members = revise(members, x, y)
    tree, state = conclusion(committee(rows, library))
    return dict(tree=tree, state=state, initial=initial, first=first)


if __name__ == "__main__":
    import json
    import sys

    def guard(event, args):
        if event == "open" or event.startswith(("os.", "socket.", "subprocess.", "ctypes.")):
            raise RuntimeError("external access during inference")

    def read(x, before):
        print(json.dumps({"probe": x, "members": before}), flush=True)
        return json.loads(input())

    sys.addaudithook(guard)
    for line in sys.stdin:
        print(json.dumps(investigate(*json.loads(line), read)), flush=True)
