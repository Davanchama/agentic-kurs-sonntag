import unittest
from pathlib import Path

from engine.config_loader import load_catalog

CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"


class TestConfigLoader(unittest.TestCase):
    def test_loads_default_catalog(self) -> None:
        catalog = load_catalog(CONFIG_DIR)
        self.assertIn("arrow", catalog.towers)
        self.assertIn("cannon", catalog.towers)
        self.assertIn("frost", catalog.towers)
        self.assertIn("scout", catalog.enemies)
        self.assertIn("runner", catalog.enemies)
        self.assertIn("tank", catalog.enemies)
        self.assertIn("valley_pass", catalog.levels)

    def test_level_has_waves_and_valid_bounds(self) -> None:
        catalog = load_catalog(CONFIG_DIR)
        level = catalog.levels["valley_pass"]
        self.assertGreaterEqual(len(level.waves), 5)
        self.assertGreater(level.starting_gold, 0)
        self.assertGreater(level.starting_lives, 0)


if __name__ == "__main__":
    unittest.main()
