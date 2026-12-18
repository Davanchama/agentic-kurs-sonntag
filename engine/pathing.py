from __future__ import annotations

from engine.models import Vec2

TILE_SIZE = 56


def grid_to_world(col: int, row: int, tile_size: int = TILE_SIZE) -> Vec2:
    return Vec2((col + 0.5) * tile_size, (row + 0.5) * tile_size)


def world_to_grid(x: float, y: float, tile_size: int = TILE_SIZE) -> tuple[int, int]:
    return int(x // tile_size), int(y // tile_size)


class Path:
    def __init__(
        self,
        waypoints: tuple[tuple[int, int], ...],
        tile_size: int = TILE_SIZE,
    ) -> None:
        if len(waypoints) < 2:
            raise ValueError("Path requires at least two waypoints.")
        self.tile_size = tile_size
        self.grid_waypoints = waypoints
        self.world_points: tuple[Vec2, ...] = tuple(
            grid_to_world(col, row, tile_size) for col, row in waypoints
        )
        self.path_tiles: frozenset[tuple[int, int]] = self._compute_path_tiles(
            waypoints
        )
        self._segment_lengths: list[float] = []
        self.total_length: float = 0.0
        for start, end in zip(self.world_points, self.world_points[1:]):
            length = start.distance_to(end)
            self._segment_lengths.append(length)
            self.total_length += length

    @staticmethod
    def _compute_path_tiles(
        waypoints: tuple[tuple[int, int], ...],
    ) -> frozenset[tuple[int, int]]:
        tiles: set[tuple[int, int]] = set()
        for (c1, r1), (c2, r2) in zip(waypoints, waypoints[1:]):
            if c1 == c2:
                step = 1 if r2 >= r1 else -1
                for r in range(r1, r2 + step, step):
                    tiles.add((c1, r))
            elif r1 == r2:
                step = 1 if c2 >= c1 else -1
                for c in range(c1, c2 + step, step):
                    tiles.add((c, r1))
            else:
                raise ValueError(
                    f"Path segment ({c1}, {r1}) -> ({c2}, {r2}) must be axis-aligned."
                )
        return frozenset(tiles)

    def position_at(self, distance: float) -> Vec2:
        if distance <= 0.0:
            return self.world_points[0]
        if distance >= self.total_length:
            return self.world_points[-1]

        remaining = distance
        for start, end, seg_len in zip(
            self.world_points, self.world_points[1:], self._segment_lengths
        ):
            if remaining <= seg_len:
                ratio = remaining / seg_len if seg_len > 0 else 0.0
                return Vec2(
                    start.x + (end.x - start.x) * ratio,
                    start.y + (end.y - start.y) * ratio,
                )
            remaining -= seg_len
        return self.world_points[-1]

    def is_buildable(
        self,
        col: int,
        row: int,
        cols: int,
        rows: int,
        occupied_tiles: set[tuple[int, int]] | frozenset[tuple[int, int]],
    ) -> bool:
        if not (0 <= col < cols and 0 <= row < rows):
            return False
        coord = (col, row)
        if coord in self.path_tiles:
            return False
        if coord in occupied_tiles:
            return False
        return True
