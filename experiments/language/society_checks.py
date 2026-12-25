import unittest
from contextlib import closing
from itertools import islice

from civilization8 import experiment
from society import Cohort, Journal, Scientist, review


class Checks(unittest.TestCase):
    def test_isolated_notebooks(self):
        a, b = Scientist("trial", 0), Scientist("trial", 1)
        original = b.vocabulary.copy()
        a.research([[5, 1], [6, 0]])
        self.assertEqual(b.notebook, [])
        self.assertEqual(b.vocabulary, original)

    def test_no_self_review(self):
        papers = [({"authors": [i], "law": [0]}, 0) for i in range(4)]
        votes = review(papers, [[[i, i % 2]] for i in range(4)])
        self.assertEqual([r["reviewers"] for r in votes["reviews"]], [[2], [3], [0], [1]])

    def test_journal(self):
        book = Journal()
        for step in range(8):
            book.publish({"authors": [0, 1], "law": [0, step]}, step)
        self.assertEqual([r["word"] for r in book.records], [7, 6, 5, 4, 3, 2])
        cohort = Cohort(2, book.records)
        self.assertEqual(cohort.journals["reset"].records, [])
        self.assertEqual(cohort.journals["archive"].records, book.records)
        self.assertTrue(all(not s.notebook for s in cohort.people))

    def test_unreplicated_claim_rejected(self):
        cohort = Cohort(7, [])
        cohort.papers = {"archive": [({"authors": [0, 1], "law": [0, 8]}, 0)]}
        _, records = cohort.decide([[], [], [[0, 1]], [[1, 0]]], 1)
        self.assertEqual(records, [])

    def test_restart_replays(self):
        with closing(experiment(22, "stable", 8)) as run:
            rows = list(islice(run, 13))
        self.assertTrue(rows[11]["records"])
        with closing(experiment(22, "stable", 8, 12, rows[11]["records"])) as resumed:
            self.assertEqual(rows[12], next(resumed))


if __name__ == "__main__":
    unittest.main()
