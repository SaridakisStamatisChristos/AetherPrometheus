"""A population of small operator languages. The simulator lives outside this process."""
from functools import lru_cache
from itertools import combinations
from random import Random
import json
import sys

AXES = list(combinations(range(8), 3))
ALL = (1 << 256) - 1
SENSORS = [sum(1 << x for x in range(256) if x >> i & 1) for i in range(8)]
WORDS = [w for w in range(0, 256, 2)
         if all(any((w >> i ^ w >> (i ^ bit)) & 1 for i in range(8))
                for bit in (1, 2, 4))]
POLICIES = ("frozen", "random", "inherit", "induce", "evolve")


def contexts(axes):
    for k in range(8):
        mask = ALL
        for j, i in enumerate(axes):
            mask &= SENSORS[i] if k >> j & 1 else ALL ^ SENSORS[i]
        yield mask


CONTEXTS = [list(contexts(axes)) for axes in AXES]


@lru_cache(None)
def formulas(word):
    result = []
    for axes, masks in zip(AXES, CONTEXTS):
        term = sum(m for j, m in enumerate(masks) if word >> j & 1)
        for i in range(8):
            if i not in axes:
                result.append((term ^ SENSORS[i], axes, i))
    return result


def pack(samples):
    return sum(1 << x for x, _ in samples), sum(y << x for x, y in samples)


def fit(word, mask, target):
    size = mask.bit_count()
    best = size + 1
    for bits, axes, sensor in formulas(word):
        errors = ((bits ^ target) & mask).bit_count()
        invert = errors * 2 > size
        loss = size - errors if invert else errors
        if loss < best:
            best = loss
            answer = (loss, word, axes, sensor, int(invert), ALL ^ bits if invert else bits)
            if not loss:
                break
    return answer


def invent(samples):
    """Induce a context table from residuals after removing one sensor."""
    mask, target = pack(samples)
    best = None
    for axes, masks in zip(AXES, CONTEXTS):
        groups = [m & mask for m in masks]
        for i in range(8):
            if i in axes:
                continue
            residual = target ^ SENSORS[i]
            word = loss = 0
            for j, group in enumerate(groups):
                ones = (residual & group).bit_count()
                zeros = group.bit_count() - ones
                word |= int(ones > zeros) << j
                loss += min(ones, zeros)
            if word & 1:
                word ^= 255
            if word in WORDS and (best is None or loss < best[0]):
                best = loss, word
                if loss == 0:
                    return word
    return best[1] if best else None


class Language:
    def __init__(self, identity, words):
        self.identity = identity
        self.words = tuple(sorted(words))
        self.score = .5
        self.age = self.losses = 0
        self.credit = dict.fromkeys(words, 0.)

    def propose(self, fits):
        self.law = min(fits[w] for w in self.words)
        return self.law[:5]

    def review(self, mask, target):
        accuracy = 1 - ((self.law[-1] ^ target) & mask).bit_count() / mask.bit_count()
        self.score = .65 * self.score + .35 * accuracy
        self.age += 1
        self.credit[self.law[1]] += accuracy - .5
        return accuracy

    def favorite(self):
        return max(self.words, key=self.credit.get)


class Population:
    def __init__(self, seed, policy):
        self.rng = Random(seed)
        self.policy = policy
        self.live = [Language(i, self.rng.sample(WORDS, 3)) for i in range(8)]
        self.serial = len(self.live)

    def propose(self, fits):
        leader = max(self.live, key=lambda member: member.score)
        proposals = [member.propose(fits) for member in self.live]
        return {"leader": leader.identity, "law": leader.law[:5], "laws": proposals}

    def update(self, validation, samples):
        mask, target = pack(validation)
        scores = [m.review(mask, target) for m in self.live]
        for m, score in zip(self.live, scores):
            m.losses = m.losses + 1 if score + .05 < max(scores) else 0
        eligible = [m for m in self.live if m.losses >= 3]
        if not eligible or self.policy == "frozen":
            return None
        retired = min(eligible, key=lambda m: m.score)
        self.live.remove(retired)
        parents = sorted(self.live, key=lambda m: -m.score)[:2]
        inherited = [] if self.policy in ("random", "induce") else [p.favorite() for p in parents]
        proposal = invent(samples) if self.policy in ("induce", "evolve") else None
        child = set(inherited)
        if proposal is not None:
            child.add(proposal)
        while len(child) < 3:
            child.add(self.rng.choice(WORDS))
        newborn = Language(self.serial, child)
        self.serial += 1
        self.live.append(newborn)
        return dict(retired=retired.identity, streak=retired.losses, age=retired.age,
                    parents=[p.identity for p in parents] if inherited else [],
                    inherited=inherited, induced=proposal, child=newborn.identity,
                    words=newborn.words)


def send(packet):
    print(json.dumps(packet), flush=True)


def season(seed, rounds):
    populations = {p: Population(seed, p) for p in POLICIES}
    send([m.words for m in populations["frozen"].live])
    for _ in range(rounds):
        training = json.loads(input())
        mask, target = pack(training)
        fits = {w: fit(w, mask, target) for w in WORDS}
        send({**{p: pop.propose(fits) for p, pop in populations.items()},
              "universal": {"law": min(fits.values())[:5]}})
        validation = json.loads(input())
        send({p: pop.update(validation, training + validation)
              for p, pop in populations.items()})


if __name__ == "__main__":
    def guard(event, args):
        if event == "open" or event.startswith(("os.", "socket.", "subprocess.", "ctypes.")):
            raise RuntimeError("external access during inference")
    sys.addaudithook(guard)
    for line in sys.stdin:
        season(*json.loads(line))
