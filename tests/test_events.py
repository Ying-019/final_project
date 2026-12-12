import unittest
from random import Random

from game.data_loader import load_game_data
from game.events import resolve_main_event, resolve_random_event
from game.state import new_game


class EventsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_game_data()

    def assert_outcome_applied(self, state, outcome, result):
        before = {**state.student.base_stats, "professor_affection": 30}
        expected = before.copy()
        for stat, delta in outcome.stat_changes.items():
            multiplier = state.student.event_multipliers.get(stat, 1)
            limit = 50 if stat == "professor_affection" else 25
            expected[stat] = min(limit, max(0, before[stat] + delta * multiplier))
        for stat in outcome.set_stats_to_max:
            expected[stat] = 25
        changed = outcome.stat_changes.keys() | set(outcome.set_stats_to_max)
        self.assertEqual(result["stat_changes"], {
            stat: expected[stat] - before[stat] for stat in changed
        })
        self.assertEqual({**state.stats, "professor_affection": state.affection}, expected)
        self.assertEqual(state.flags, {"broke_curse": False, **outcome.set_flags})

    def test_all_main_event_options_and_both_outcomes(self):
        for event in self.data["main_events"]:
            for choice in event.choices:
                for seed, success, outcome in (
                    (1, True, choice.success),
                    (0, False, choice.failure),
                ):
                    with self.subTest(event=event.id, choice=choice.id, success=success):
                        state = new_game(self.data["students"][0])
                        result = resolve_main_event(state, event, choice.id, Random(seed))
                        self.assertIs(result["success"], success)
                        self.assertEqual(result["text"], outcome.text)
                        self.assert_outcome_applied(state, outcome, result)

    def test_all_random_event_options(self):
        for event in self.data["random_events"]:
            for choice in event.choices:
                with self.subTest(event=event.id, choice=choice.id):
                    state = new_game(self.data["students"][0])
                    result = resolve_random_event(state, event, choice.id)
                    self.assertEqual(result["text"], choice.outcome.text or choice.text)
                    self.assert_outcome_applied(state, choice.outcome, result)

    def test_invalid_options_leave_state_and_rng_unchanged(self):
        student = self.data["students"][0]
        state = new_game(student)
        rng = Random(42)
        before = rng.getstate()
        with self.assertRaises(ValueError):
            resolve_main_event(state, self.data["main_events"][0], 5, rng)
        with self.assertRaises(ValueError):
            resolve_random_event(state, self.data["random_events"][0], 3)
        self.assertEqual(state, new_game(student))
        self.assertEqual(rng.getstate(), before)
