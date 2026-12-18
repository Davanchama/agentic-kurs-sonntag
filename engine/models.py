from __future__ import annotations

import math
from dataclasses import dataclass, field
from enum import Enum


@dataclass(frozen=True)
class Vec2:
    x: float
    y: float

    def distance_to(self, other: Vec2) -> float:
        return math.hypot(self.x - other.x, self.y - other.y)


class GameStatus(Enum):
    READY = "ready"
    WAVE_ACTIVE = "wave_active"
    WON = "won"
    LOST = "lost"


@dataclass(frozen=True)
class TowerType:
    id: str
    name: str
    cost: int
    range_tiles: float
    damage: float
    fire_rate: float
    projectile_speed: float
    splash_radius: float
    slow_factor: float
    slow_duration: float
    targeting: str
    color: str


@dataclass(frozen=True)
class EnemyType:
    id: str
    name: str
    max_hp: float
    speed_tiles_per_sec: float
    reward: int
    life_cost: int
    radius: int
    color: str


@dataclass(frozen=True)
class WaveGroup:
    enemy_id: str
    count: int
    interval: float


@dataclass(frozen=True)
class WaveConfig:
    groups: tuple[WaveGroup, ...]


@dataclass(frozen=True)
class LevelConfig:
    id: str
    name: str
    cols: int
    rows: int
    starting_gold: int
    starting_lives: int
    waypoints: tuple[tuple[int, int], ...]
    waves: tuple[WaveConfig, ...]


@dataclass(frozen=True)
class GameCatalog:
    towers: dict[str, TowerType]
    enemies: dict[str, EnemyType]
    levels: dict[str, LevelConfig]


@dataclass
class Enemy:
    id: int
    enemy_type: EnemyType
    position: Vec2
    hp: float
    max_hp: float
    progress: float = 0.0
    slow_factor: float = 1.0
    slow_timer: float = 0.0
    alive: bool = True
    reached_goal: bool = False


@dataclass
class Tower:
    id: int
    tower_type: TowerType
    col: int
    row: int
    position: Vec2
    cooldown: float = 0.0


@dataclass
class Projectile:
    id: int
    source_tower_type: TowerType
    position: Vec2
    target_enemy_id: int
    last_target_position: Vec2
    speed: float
    damage: float
    splash_radius: float
    slow_factor: float
    slow_duration: float
    active: bool = True


@dataclass
class SpawnEvent:
    spawn_time: float
    enemy_id: str
