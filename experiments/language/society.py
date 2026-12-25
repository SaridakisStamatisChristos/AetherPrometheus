"""Private notebooks, joint papers and external replication. No generator imports."""
from random import Random
import json
import sys

if __name__ == "__main__":
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent))

from evolution import WORDS, fit, invent, pack

POLICIES = ("solo", "review", "teams", "reset", "archive")


class Scientist:
    def __init__(self, seed, index):
        self.index = index
        self.rng = Random(f"scientist/{seed}/{index}")
        self.vocabulary = self.rng.sample(WORDS, 4)
        self.notebook = []

    def design(self, slots, budget):
        return self.rng.sample(slots, budget + 8)

    def research(self, readings):
        self.notebook.append(readings)
        term = invent(readings)
        if term is not None:
            self.vocabulary = [term] + [w for w in self.vocabulary if w != term][:3]
        return self.vocabulary.copy()


class Journal:
    """A journal only imports definitions that passed external replication."""
    def __init__(self, records=()):
        self.records = [dict(record) for record in records]

    def publish(self, paper, step):
        word = paper["law"][1]
        self.records = [r for r in self.records if r["word"] != word]
        self.records.insert(0, dict(word=word, step=step, authors=paper["authors"]))
        del self.records[6:]


def write(authors, samples, concepts, journal=None):
    references = [] if journal is None else journal.records
    terms = list(dict.fromkeys([r["word"] for r in references] + concepts))
    mask, target = pack(samples)
    # Earlier entries win ties so a previously replicated definition gets priority.
    law = min((fit(w, mask, target) for w in terms), key=lambda row: row[0])
    citation = next((r["step"] for r in references if r["word"] == law[1]), None)
    return dict(authors=authors, law=law[:5], citation=citation), law[-1]


def review(papers, replications, solo=False):
    reviews = []
    for paper, bits in papers:
        reviewers = paper["authors"] if solo else [i ^ 2 for i in paper["authors"]]
        errors = [sum((bits >> x & 1) != y for x, y in replications[i]) for i in reviewers]
        reviews.append(dict(reviewers=reviewers, errors=errors))
    winner = min(range(len(papers)), key=lambda i: (sum(reviews[i]["errors"]), papers[i][0]["law"][0]))
    return dict(winner=winner, reviews=reviews)


class Cohort:
    def __init__(self, seed, records):
        self.people = [Scientist(seed, i) for i in range(4)]
        self.journals = {"reset": Journal(), "archive": Journal(records)}

    def submit(self, readings):
        terms = [s.research(rows) for s, rows in zip(self.people, readings, strict=True)]
        singles = [write([i], readings[i], terms[i]) for i in range(4)]
        # Each policy is a counterfactual over the same private evidence.
        self.papers = {"solo": singles, "review": singles, "teams": [], "reset": [], "archive": []}
        for i in (0, 2):
            rows = readings[i] + readings[i+1]
            joint = invent(rows)
            concepts = ([joint] if joint is not None else []) + terms[i] + terms[i+1]
            for policy in ("teams", "reset", "archive"):
                self.papers[policy].append(write([i, i+1], rows, concepts, self.journals.get(policy)))
        return {p: [paper for paper, _ in papers] for p, papers in self.papers.items()}

    def decide(self, replications, step):
        decisions = {}
        for policy, papers in self.papers.items():
            decision = review(papers, replications, policy == "solo")
            idx = decision["winner"]
            if policy in self.journals and not sum(decision["reviews"][idx]["errors"]):
                self.journals[policy].publish(papers[idx][0], step)
            decisions[policy] = decision
        return [decisions, self.journals["archive"].records]


def send(value):
    print(json.dumps(value), flush=True)


if __name__ == "__main__":
    def guard(event, args):
        if event == "open" or event.startswith(("os.", "socket.", "subprocess.", "ctypes.")):
            raise RuntimeError("external access during inference")

    sys.addaudithook(guard)
    seed, records = json.loads(input())
    cohort = Cohort(seed, records)
    send("ready")
    for line in sys.stdin:
        step, pools, budget = json.loads(line)
        send([s.design(pool, budget) for s, pool in zip(cohort.people, pools, strict=True)])
        send(cohort.submit(json.loads(input())))
        send(cohort.decide(json.loads(input()), step))
