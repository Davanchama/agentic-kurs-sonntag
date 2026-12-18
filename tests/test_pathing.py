import unittest

from engine.pathing import Path, grid_to_world, world_to_grid


class TestPathing(unittest.TestCase):
    def setUp(self) -> None:
        self.path = Path(((0, 1), (3, 1), (3, 4)), tile_size=50)

    def test_grid_world_roundtrip(self) -> None:
        world = grid_to_world(4, 2, tile_size=50)
        self.assertEqual(world.x, 225.0)
        self.assertEqual(world.y, 125.0)
        self.assertEqual(world_to_grid(world.x, world.y, tile_size=50), (4, 2))

    def test_path_tiles_cover_segments(self) -> None:
        expected = {(0, 1), (1, 1), (2, 1), (3, 1), (3, 2), (3, 3), (3, 4)}
        self.assertEqual(self.path.path_tiles, expected)

    def test_position_interpolation(self) -> None:
        self.assertEqual(self.path.total_length, 300.0)
        start = self.path.position_at(0.0)
        mid = self.path.position_at(150.0)
        end = self.path.position_at(300.0)
        self.assertEqual((start.x, start.y), (25.0, 75.0))
        self.assertEqual((mid.x, mid.y), (175.0, 75.0))
        self.assertEqual((end.x, end.y), (175.0, 225.0))

    def test_is_buildable_rejects_path_occupied_and_out_of_bounds(self) -> None:
        occupied = {(1, 2)}
        self.assertFalse(self.path.is_buildable(2, 1, 5, 5, occupied))
        self.assertFalse(self.path.is_buildable(1, 2, 5, 5, occupied))
        self.assertFalse(self.path.is_buildable(-1, 0, 5, 5, occupied))
        self.assertFalse(self.path.is_buildable(5, 0, 5, 5, occupied))
        self.assertTrue(self.path.is_buildable(0, 0, 5, 5, occupied))


if __name__ == "__main__":
    unittest.main()
