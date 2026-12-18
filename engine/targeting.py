from __future__ import annotations

from engine.models import Enemy, Tower


def select_target(
    tower: Tower,
    enemies: list[Enemy],
    tile_size: float,
) -> Enemy | None:
    max_range = tower.tower_type.range_tiles * tile_size
    candidates: list[Enemy] = [
        enemy
        for enemy in enemies
        if enemy.alive
        and not enemy.reached_goal
        and tower.position.distance_to(enemy.position) <= max_range
    ]
    if not candidates:
        return None

    mode = tower.tower_type.targeting
    if mode == "first":
        return max(candidates, key=lambda e: e.progress)
    if mode == "closest":
        return min(
            candidates,
            key=lambda e: (tower.position.distance_to(e.position), -e.progress),
        )
    if mode == "strongest":
        return max(candidates, key=lambda e: (e.hp, e.progress))

    raise ValueError(f"Unsupported targeting mode: {mode}")
