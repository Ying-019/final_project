import unittest
from decimal import Decimal

from game.data_loader import load_game_data
from game.models import Choice
from game.rules import apply_stat_changes, calc_success_rate, clamp, is_maxed
from game.state import new_game


class RulesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_game_data()

    def test_multiplier_and_bounds(self):
        state = new_game(self.data["students"][0])
        self.assertEqual(clamp(26, 0, 25), 25)
        self.assertEqual(
            apply_stat_changes(state, {"social": 1, "professor_affection": 1}),
            {"social": 2, "professor_affection": Decimal("1.5")},
        )
        self.assertEqual(
            apply_stat_changes(state, {"social": 99, "professor_affection": 99}),
            {"social": 9, "professor_affection": Decimal("18.5")},
        )
        self.assertTrue(is_maxed(state, "social"))
        self.assertEqual(apply_stat_changes(state, {"social": 1}), {"social": 0})
        self.assertEqual(apply_stat_changes(state, {"social": -1}), {"social": -2})
        self.assertEqual(
            apply_stat_changes(state, {"social": -99, "professor_affection": -99}),
            {"social": -23, "professor_affection": -50},
        )
        self.assertEqual((state.stats["social"], state.affection), (0, 0))

    def test_unscaled_allocation_and_special_max(self):
        state = new_game(self.data["students"][0])
        self.assertEqual(apply_stat_changes(state, {"social": 1}, False), {"social": 1})
        self.assertEqual(apply_stat_changes(state, {"romance": "MAX"}), {"romance": 11})
        self.assertEqual(state.stats["romance"], 25)

    def test_three_success_rate_examples(self):
        state = new_game(self.data["students"][0])
        state.stats["fitness"] = 25
        for success, failure, expected in (
            ({"fitness": 1}, {"fitness": -2}, "0.60"),
            ({"intelligence": 2}, {"fitness": -1}, "0.60"),
            ({"intelligence": 1}, {"social": -1}, "0.50"),
        ):
            with self.subTest(success=success, failure=failure):
                choice = Choice.from_dict({
                    "id": 1,
                    "text": "測試選項",
                    "success": {"stat_changes": success},
                    "failure": {"stat_changes": failure},
                })
                self.assertEqual(calc_success_rate(state, choice), Decimal(expected))

    def test_stacking_and_story_effect(self):
        state = new_game(self.data["students"][4])
        state.stats.update(fitness=25, social=25, romance=25)
        _, barbecue, christmas = self.data["main_events"]
        self.assertEqual(calc_success_rate(state, barbecue.choices[2]), Decimal("0.90"))
        self.assertEqual(calc_success_rate(state, christmas.choices[1]), Decimal("0.80"))
        choice = Choice.from_dict({
            "id": 1,
            "text": "測試成功率上限",
            "success": {"stat_changes": {stat: 1 for stat in state.stats}},
            "failure": {"stat_changes": {"fitness": -1}},
        })
        state.stats["intelligence"] = 25
        self.assertEqual(calc_success_rate(state, choice), Decimal("1"))
