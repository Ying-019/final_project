import unittest

from game.engine import Game, GameError


def play(seed, *, retry=False):
    game = Game()
    game.start(seed)
    steps = []
    results = []
    while True:
        step = game.get_current_step()
        steps.append(step)
        phase = step["phase"]
        if phase == "summary":
            break

        if phase == "character_selection":
            choice = "E"
        elif phase in ("initial_allocation", "midterm_allocation"):
            choice = {}
            remaining = step["points"]
            for option in step["options"]:
                points = min(remaining, option["max_points"])
                choice[option["id"]] = points
                remaining -= points
        else:
            choice = step["options"][0]["id"]

        if retry:
            invalid = {} if "points" in step else 999
            try:
                game.submit(invalid)
            except GameError:
                assert game.get_current_step() == step
            else:
                raise AssertionError(f"應拒絕 {phase} 的無效選擇")
        results.append(game.submit(choice))

    return game, steps, results


class EngineTest(unittest.TestCase):
    def test_full_game(self):
        game, steps, results = play(42)
        self.assertEqual([step["phase"] for step in steps], [
            "character_selection", "initial_allocation", "main_event_1", "random_event_1",
            "main_event_2", "random_event_2", "midterm_allocation", "main_event_3",
            "random_event_3", "summary",
        ])
        self.assertEqual([result["next_phase"] for result in results],
                         [step["phase"] for step in steps[1:]])
        self.assertEqual(steps[1]["points"], 10)
        self.assertIn(steps[6]["rolled_points"], range(1, 7))
        ids = [step["event_id"] for step in steps if step["phase"].startswith("random_event_")]
        self.assertEqual(len(set(ids)), 3)
        self.assertNotIn("d", ids[1:])
        self.assertNotIn("h", ids[:2])
        self.assertTrue(game.is_finished())
        self.assertEqual(game.get_ending(), steps[-1]["ending"])
        with self.assertRaisesRegex(GameError, "已結束"):
            game.submit(1)

    def test_invalid_submissions_do_not_advance_or_change_seeded_results(self):
        _, steps, results = play(42)
        _, retry_steps, retry_results = play(42, retry=True)
        self.assertEqual(steps, retry_steps)
        self.assertEqual(results, retry_results)

    def test_before_start_and_restart(self):
        game = Game()
        self.assertFalse(game.is_finished())
        with self.assertRaisesRegex(GameError, "start"):
            game.get_current_step()
        with self.assertRaisesRegex(GameError, "尚未結束"):
            game.get_ending()
        game, steps, _ = play(42)
        game.start(42)
        self.assertFalse(game.is_finished())
        self.assertEqual(game.get_current_step(), steps[0])
