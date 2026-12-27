"""Mechanism checks and independent replay of all post-adoption visits."""
import json
import sys
import unittest

from culture import ARMS, DAYS, GENERATIONS, SIZE, cohort, schedule, visit
from culture_campaign import experiment


class Checks(unittest.TestCase):
    def test_symmetric_outcomes(self):
        for rich in (-1, 1):
            for mark in (-1, 1):
                for guess in (-1, 1):
                    w, sent, hit = visit(0, mark, rich, (guess, -mark))
                    self.assertEqual((w, sent, hit), (rich * mark, mark, guess == rich))
                    self.assertEqual(visit(0, mark, rich, (guess, -mark), delayed=True)[1], -mark)

    def test_no_contact(self):
        self.assertEqual(cohort([20]*SIZE, "a", cut=True), cohort([-20]*SIZE, "a", cut=True))

    def test_no_birth_memory(self):
        adults = [20]*SIZE
        young, _ = cohort(adults, "b")
        self.assertEqual(adults, [20]*SIZE)
        self.assertTrue(all(abs(w) <= DAYS for w in young))

    def test_repeat(self):
        self.assertEqual(experiment(19, "blank"), experiment(19, "blank"))


def replay(old, seed, g, arm):
    # Reconstruct using a match/mismatch counter and known resource,
    # independent of visit(), its outcome inference and sign().
    scores = old + [0]*SIZE
    hits = 0
    for order, shared, draws in schedule(f"relay/{seed}/{g}", 2*SIZE):
        previous = 0
        for i in order:
            guess, coin, personal = draws[i]
            food = personal if arm == "private" else shared
            prior = scores[i]
            if prior and previous:
                guess = previous if prior > 0 else -previous
            if i >= SIZE:
                hits += guess == food
            if previous:
                scores[i] += 1 if previous == food else -1
            value = prior if arm == "delayed" else scores[i]
            if arm == "break" and g == 5 and i < SIZE:
                previous = 0
            elif arm == "untied" or not value:
                previous = coin
            else:
                previous = food if value > 0 else -food
    return scores[SIZE:], hits


def audit(path, start):
    with open(path) as log:
        rows = [json.loads(line) for line in log]
    assert [(r["origin"], r["seed"]) for r in rows] == [
        (o, s) for o in ("blank", "evolved") for s in range(start, start+64)]
    for row in rows:
        seed = row["seed"]
        assert set(row["arms"]) == set(ARMS)
        for arm, trace in row["arms"].items():
            assert len(trace) == GENERATIONS
            assert len(trace[0]["weights"]) == len(trace[0]["hits"]) == 2
            assert all(len(p) == SIZE and max(map(abs, p)) <= DAYS for p in trace[0]["weights"])
            assert all(0 <= h <= SIZE*DAYS for h in trace[0]["hits"])
            for g, step in enumerate(trace[1:], 2):
                previous = trace[g-2]["weights"]
                for i in (0, 1):
                    pop = previous[i].copy()
                    if g == 5 and arm in ("quarter", "transpose"):
                        n = 3 if arm == "quarter" else SIZE
                        pop[:n] = previous[1-i][:n]
                    assert replay(pop, seed, g, arm) == (step["weights"][i], step["hits"][i])
            if arm == "break":
                assert all(s["weights"][0] == s["weights"][1] for s in trace[4:])
    print("Verified", len(rows), "pairs across", len(ARMS), "arms")


if __name__ == "__main__":
    if len(sys.argv) == 3:
        audit(sys.argv[1], int(sys.argv[2]))
    else:
        unittest.main()
