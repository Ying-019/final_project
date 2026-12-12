import unittest
from decimal import Decimal
from itertools import product

from game.data_loader import load_game_data
from game.ending import academic_tier, build_ending, get_comment, stat_tier
from game.state import new_game


class EndingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_game_data()
        cls.ending = cls.data["ending"]

    def test_academic_boundaries(self):
        for value, tier in (("64.99", "retake"), ("65", "pass"),
                            ("87.99", "pass"), ("88", "honors")):
            with self.subTest(value=value):
                self.assertEqual(academic_tier(Decimal(value), ending=self.ending), tier)

    def test_stat_boundaries(self):
        for stat in ("social", "fitness"):
            for value, tier in (("11.99", "low"), ("12", "medium"),
                                ("17.99", "medium"), ("18", "high")):
                with self.subTest(stat=stat, value=value):
                    self.assertEqual(stat_tier(Decimal(value), stat=stat, ending=self.ending), tier)

    def test_all_comments(self):
        levels = ("high", "medium", "low")
        comments = [
            get_comment(academic, social, fitness, ending=self.ending)
            for academic, social, fitness in product(("honors", "pass", "retake"), levels, levels)
        ]
        self.assertEqual(len(set(comments)), 27)
        self.assertTrue(all(comment.strip() for comment in comments))

    def test_build_ending_and_labels(self):
        state = new_game(self.data["students"][0])
        state.affection = 38
        state.stats.update(intelligence=25, social=25, fitness=18)
        result = build_ending(state)
        self.assertEqual(result, {
            "score": Decimal("88"),
            "academic_tier": "honors",
            "academic_label": "書卷獎",
            "comment": "六邊形戰士",
            "labels": ["社交恐怖份子", "單身萬歲"],
            "stats": state.stats,
        })
        state.flags["broke_curse"] = True
        state.stats["social"] = 24
        self.assertEqual(build_ending(state)["labels"], ["恨帥潮/美潮"])
        self.assertEqual(result["stats"]["social"], 25)
