import unittest
from decimal import Decimal
from random import Random

from game.data_loader import load_game_data
from game.dice import draw_random_events, roll_die, roll_success


class DiceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_game_data()
        cls.events = cls.data["random_events"]
        cls.weights = next(
            student.midterm_die_weights for student in cls.data["students"]
            if student.id == "E"
        )

    def test_seed_reproduces_all_draws(self):
        def draw(seed):
            rng = Random(seed)
            return (
                [roll_success(Decimal("0.7"), rng) for _ in range(10)],
                [roll_die(self.weights, rng) for _ in range(10)],
                [event.id for event in draw_random_events(self.events, rng=rng)],
            )

        self.assertEqual(draw(42), draw(42))
        self.assertEqual(
            [roll_die(self.weights, rng) for rng in (Random(7), Random(42))],
            [roll_die([1, 1, 1, 2, 2, 2], rng) for rng in (Random(7), Random(42))],
        )

    def test_success_rate_limits(self):
        rng = Random(42)
        self.assertFalse(roll_success(0, rng))
        self.assertTrue(roll_success(1, rng))

    def test_weighted_die_distribution(self):
        rng = Random(42)
        count = 60_000
        high_rolls = sum(roll_die(self.weights, rng) >= 4 for _ in range(count))
        self.assertAlmostEqual(high_rolls / count, 2 / 3, delta=0.01)

    def test_random_event_positions_are_restricted_but_optional(self):
        rng = Random(42)
        first_ids = set()
        third_ids = set()
        for _ in range(200):
            ids = [event.id for event in draw_random_events(self.events, rng=rng)]
            self.assertEqual(len(set(ids)), 3)
            self.assertNotIn("d", ids[1:])
            self.assertNotIn("h", ids[:2])
            first_ids.add(ids[0])
            third_ids.add(ids[2])
        self.assertIn("d", first_ids)
        self.assertIn("h", third_ids)
        self.assertGreater(len(first_ids), 1)
        self.assertGreater(len(third_ids), 1)
