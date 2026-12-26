import unittest
from collections import Counter

from flow import project_card
from server import fixture, snapshot


class Projection(unittest.TestCase):
    def setUp(self):
        self.cards = {row["id"]: row for row in snapshot()}

    def test_one_position_per_card(self):
        self.assertEqual(len(self.cards), 10)
        self.assertEqual(Counter(row["state"] for row in self.cards.values()),
                         {"在途": 7, "退修": 1, "待核对": 1, "已交付": 1})

    def test_old_approval_not_inherited(self):
        self.assertEqual(self.cards["OR-05"]["gate"], 2)

    def test_return(self):
        self.assertEqual(self.cards["OR-04"]["state"], "退修")
        self.assertEqual(self.cards["OR-04"]["gate"], 0)

    def test_conflict(self):
        self.assertEqual(self.cards["LU-02"]["state"], "待核对")

    def test_approval_without_merge(self):
        self.assertEqual(self.cards["LU-01"]["gate"], 4)
        self.assertEqual(self.cards["OR-06"]["gate"], 5)

    def test_missing_stage(self):
        card = fixture("S", "Orbit", "test", 5, "")
        card["lifecycle"]["inferred_progress"]["evidence"].pop(1)
        self.assertEqual(project_card(card)[1], "待核对")
