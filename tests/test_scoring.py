import unittest
from dataclasses import replace
from decimal import Decimal

from game.data_loader import load_game_data
from game.scoring import average_base_score, exam_score, semester_score
from game.state import new_game


class ScoringTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = load_game_data()
        cls.student = data["students"][0]
        cls.professors = data["professors"]

    def test_rulebook_semester_example(self):
        state = new_game(self.student)
        state.affection = 40
        state.stats["intelligence"] = 21
        # 教授甲的倍率在這個測試中調整為 1.1，使五科基準平均為 84。
        professors = [replace(self.professors[0], exam_score_multiplier=Decimal("1.1")),
                      *self.professors[1:]]
        self.assertEqual(average_base_score(professors), Decimal("84"))
        self.assertEqual(semester_score(state, professors=professors), Decimal("82"))
        self.assertEqual(average_base_score(self.professors), Decimal("85.6"))
        self.assertEqual(semester_score(state), Decimal("82.4"))

    def test_exam_score_adds_intelligence_and_caps(self):
        state = new_game(self.student)
        state.stats["intelligence"] = Decimal("21.5")
        self.assertEqual(exam_score(state, self.professors[1]), Decimal("69.5"))
        self.assertEqual(exam_score(state, self.professors[2]), Decimal("100"))

    def test_perfect_intelligence(self):
        state = new_game(self.student)
        state.stats["intelligence"] = 25
        self.assertTrue(all(exam_score(state, professor) == 100 for professor in self.professors))
        self.assertEqual(semester_score(state), Decimal("80"))
        state.affection = 50
        self.assertEqual(semester_score(state), Decimal("100"))
