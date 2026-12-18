import unittest
from pathlib import Path

from engine.config_loader import load_catalog
from engine.game_state import GameState
from engine.models import GameStatus

CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"


class TestGameState(unittest.TestCase):
    def setUp(self) -> None:
        self.catalog = load_catalog(CONFIG_DIR)

    def test_place_tower_deducts_gold_and_blocks_tile(self) -> None:
        state = GameState(self.catalog)
        initial_gold = state.gold
        arrow_cost = self.catalog.towers["arrow"].cost

        tower = state.place_tower("arrow", 2, 1)
        self.assertEqual(tower.col, 2)
        self.assertEqual(tower.row, 1)
        self.assertEqual(state.gold, initial_gold - arrow_cost)
        self.assertFalse(state.can_place_tower("arrow", 2, 1))

    def test_cannot_place_tower_on_path(self) -> None:
        state = GameState(self.catalog)
        self.assertFalse(state.can_place_tower("arrow", 0, 2))
        with self.assertRaises(ValueError):
            state.place_tower("arrow", 0, 2)

    def test_undefended_waves_cause_loss(self) -> None:
        state = GameState(self.catalog)
        state.lives = 3
        state.start_next_wave()
        for _ in range(3000):
            if state.status == GameStatus.LOST:
                break
            state.tick(0.05)
        self.assertEqual(state.status, GameStatus.LOST)
        self.assertEqual(state.lives, 0)

    def test_defended_wave_clears_and_earns_gold(self) -> None:
        state = GameState(self.catalog)
        state.place_tower("arrow", 2, 1)
        state.place_tower("arrow", 3, 1)
        state.place_tower("arrow", 3, 3)
        gold_before_wave = state.gold

        self.assertTrue(state.start_next_wave())
        for _ in range(2000):
            if state.status != GameStatus.WAVE_ACTIVE:
                break
            state.tick(0.05)

        self.assertEqual(state.status, GameStatus.READY)
        self.assertGreater(state.gold, gold_before_wave)
        self.assertGreater(state.total_kills, 0)
        self.assertEqual(state.lives, state.level.starting_lives)


if __name__ == "__main__":
    unittest.main()
