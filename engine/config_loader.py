from __future__ import annotations

import json
from pathlib import Path

from engine.models import (
    EnemyType,
    GameCatalog,
    LevelConfig,
    TowerType,
    WaveConfig,
    WaveGroup,
)

VALID_TARGETING_MODES = frozenset({"first", "closest", "strongest"})


def _read_json(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, list):
        raise ValueError(f"Expected a JSON list in {path.name}")
    return data


def _validate_waypoints(
    waypoints: tuple[tuple[int, int], ...], cols: int, rows: int, level_id: str
) -> None:
    if len(waypoints) < 2:
        raise ValueError(f"Level '{level_id}' must have at least 2 waypoints")
    for col, row in waypoints:
        if not (0 <= col < cols and 0 <= row < rows):
            raise ValueError(
                f"Waypoint ({col}, {row}) out of bounds in level '{level_id}'"
            )
    for (c1, r1), (c2, r2) in zip(waypoints, waypoints[1:]):
        if c1 != c2 and r1 != r2:
            raise ValueError(
                f"Diagonal path segment ({c1}, {r1}) -> ({c2}, {r2}) in level '{level_id}'"
            )
        if c1 == c2 and r1 == r2:
            raise ValueError(
                f"Duplicate consecutive waypoint ({c1}, {r1}) in level '{level_id}'"
            )


def load_catalog(config_dir: Path) -> GameCatalog:
    towers_raw = _read_json(config_dir / "towers.json")
    enemies_raw = _read_json(config_dir / "enemies.json")
    levels_raw = _read_json(config_dir / "levels.json")

    towers: dict[str, TowerType] = {}
    for entry in towers_raw:
        targeting = entry["targeting"]
        if targeting not in VALID_TARGETING_MODES:
            raise ValueError(
                f"Unknown targeting mode '{targeting}' for tower '{entry['id']}'"
            )
        tower = TowerType(
            id=entry["id"],
            name=entry["name"],
            cost=int(entry["cost"]),
            range_tiles=float(entry["range_tiles"]),
            damage=float(entry["damage"]),
            fire_rate=float(entry["fire_rate"]),
            projectile_speed=float(entry["projectile_speed"]),
            splash_radius=float(entry["splash_radius"]),
            slow_factor=float(entry["slow_factor"]),
            slow_duration=float(entry["slow_duration"]),
            targeting=targeting,
            color=entry["color"],
        )
        towers[tower.id] = tower

    enemies: dict[str, EnemyType] = {}
    for entry in enemies_raw:
        enemy = EnemyType(
            id=entry["id"],
            name=entry["name"],
            max_hp=float(entry["max_hp"]),
            speed_tiles_per_sec=float(entry["speed_tiles_per_sec"]),
            reward=int(entry["reward"]),
            life_cost=int(entry["life_cost"]),
            radius=int(entry["radius"]),
            color=entry["color"],
        )
        enemies[enemy.id] = enemy

    levels: dict[str, LevelConfig] = {}
    for entry in levels_raw:
        cols = int(entry["cols"])
        rows = int(entry["rows"])
        waypoints = tuple((int(c), int(r)) for c, r in entry["waypoints"])
        _validate_waypoints(waypoints, cols, rows, entry["id"])

        waves: list[WaveConfig] = []
        for wave_raw in entry["waves"]:
            groups: list[WaveGroup] = []
            for group_raw in wave_raw["groups"]:
                enemy_id = group_raw["enemy_id"]
                if enemy_id not in enemies:
                    raise ValueError(
                        f"Unknown enemy_id '{enemy_id}' in level '{entry['id']}'"
                    )
                groups.append(
                    WaveGroup(
                        enemy_id=enemy_id,
                        count=int(group_raw["count"]),
                        interval=float(group_raw["interval"]),
                    )
                )
            waves.append(WaveConfig(groups=tuple(groups)))

        level = LevelConfig(
            id=entry["id"],
            name=entry["name"],
            cols=cols,
            rows=rows,
            starting_gold=int(entry["starting_gold"]),
            starting_lives=int(entry["starting_lives"]),
            waypoints=waypoints,
            waves=tuple(waves),
        )
        levels[level.id] = level

    return GameCatalog(towers=towers, enemies=enemies, levels=levels)
