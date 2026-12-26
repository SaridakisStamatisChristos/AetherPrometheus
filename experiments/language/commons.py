"""One blind worker for the five binary research engines."""
import json
from pathlib import Path
from random import Random
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).parent))

from evolution import Population, Language, fit, pack
from inquiry import select, revise
from lexicon import study
from revision import predict, induce, probe
from society import Cohort


def snapshot(pop):
    return [dict(id=m.identity, words=m.words, score=m.score, age=m.age,
                 losses=m.losses, credit=[m.credit[w] for w in m.words]) for m in pop.live]


def restore(seed, state):
    pop = Population(seed, "evolve")
    if state:
        pop.live = []
        for record in state["languages"]:
            m = Language(record["id"], record["words"])
            m.age, m.losses, m.score = record["age"], record["losses"], record["score"]
            m.credit = dict(zip(m.words, record["credit"], strict=True))
            pop.live.append(m)
        pop.serial = state["serial"]
    return pop


def expression(law):
    _, word, axes, sensor, invert = law
    return dict(args=[dict(word=f"{word:08b}"[::-1], args=axes), sensor],
                table="1001" if invert else "0110")


def research(seed, step, state, imports, budget, observe):
    cohort = Cohort(seed, state.get("journal", []))
    if state and (step - 1) % 12:
        for person, vocab in zip(cohort.people, state["vocab"], strict=True):
            person.vocabulary = vocab
    pop = restore(seed, state)
    # The first institute has access to cross-domain definitions. The second
    # supplies a competing explanation from its own vocabulary.
    for person in cohort.people[:2]:
        person.vocabulary = list(dict.fromkeys(imports + person.vocabulary))[:4]
    pool = list(range(256))
    Random(seed).shuffle(pool)
    plans = [s.design(pool[i::4], 8) for i, s in enumerate(cohort.people)]
    train = [observe(plan[:8]) for plan in plans]
    rows = sum(train, [])
    submissions = cohort.submit(train)["archive"]
    mask, target = pack(rows)
    fits = {w: fit(w, mask, target) for m in pop.live for w in m.words}
    elected = pop.propose(fits)
    prior = [f"{r['word']:08b}"[::-1] for r in state.get("journal", [])]
    invention = study(rows, "transfer", prior)
    reviews = [observe(plan[8:]) for plan in plans]
    decision = cohort.decide(reviews, step)[0]["archive"]
    society = submissions[decision["winner"]]
    validation = sum(reviews, [])
    birth = pop.update(validation, rows)
    models = {"society": expression(society["law"]), "evolution": expression(elected["law"])}
    # Pool transferred operators into one independently testable candidate.
    analogy = None
    if imports:
        analogy = min(fit(w, mask, target) for w in imports)[:5]
        models["analogy"] = expression(analogy)
    if invention["tree"]:
        models["lexicon"] = invention["tree"]
    samples = dict(rows + validation)
    remaining = [i for i in pool if i not in samples]
    predictions = {k: bytes(predict(t, i) for i in range(256)) for k, t in models.items()}
    members = [(v, None, {0: 0, 1: 1}) for v in dict.fromkeys(predictions.values())]
    for _ in range(budget // 2):
        x = select(members, remaining)
        remaining.remove(x)
        samples[x] = observe([x])[0][1]
        members = revise(members, x, samples[x])
    losses = {k: sum(v[i] != y for i, y in samples.items()) for k, v in predictions.items()}
    winner = min(losses, key=losses.get)
    residual = {i: predictions[winner][i] ^ y for i, y in samples.items()}
    for _ in range(budget - budget // 2):
        x = probe(residual, remaining)
        remaining.remove(x)
        residual[x] = predictions[winner][x] ^ observe([x])[0][1]
    guards = induce(residual)
    updated = dict(languages=snapshot(pop), serial=pop.serial,
                   vocab=[s.vocabulary for s in cohort.people],
                   journal=cohort.journals["archive"].records)
    return dict(state=updated, analogy=analogy, papers=submissions, decision=decision, election=elected,
                birth=birth, invention=invention, proposals=models, losses=losses,
                winner=winner, guards=guards, contradictions=sum(residual.values()))


if __name__ == "__main__":
    def guard(event, args):
        if event == "open" or event.startswith(("os.", "socket.", "subprocess.", "ctypes.")):
            raise RuntimeError("external access during inference")

    def observe(indices):
        print(json.dumps({"measure": indices}), flush=True)
        return json.loads(input())

    sys.addaudithook(guard)
    for line in sys.stdin:
        print(json.dumps(research(*json.loads(line), observe)), flush=True)
