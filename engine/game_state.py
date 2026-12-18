from __future__ import annotations

from engine.combat import advance_projectiles, update_enemy_status
from engine.models import (
    Enemy,
    GameCatalog,
    GameStatus,
    LevelConfig,
    Projectile,
    SpawnEvent,
    Tower,
)
from engine.pathing import TILE_SIZE, Path, grid_to_world
from engine.targeting import select_target


class GameState:
    def __init__(
        self,
        catalog: GameCatalog,
        level_id: str | None = None,
        tile_size: int = TILE_SIZE,
    ) -> None:
        self.catalog = catalog
        if level_id is None:
            level_id = next(iter(catalog.levels))
        self.level: LevelConfig = catalog.levels[level_id]
        self.tile_size = tile_size
        self.path = Path(self.level.waypoints, tile_size=tile_size)

        self.gold: int = self.level.starting_gold
        self.lives: int = self.level.starting_lives
        self.wave_index: int = 0
        self.status: GameStatus = GameStatus.READY

        self.towers: list[Tower] = []
        self.enemies: list[Enemy] = []
        self.projectiles: list[Projectile] = []
        self._spawn_queue: list[SpawnEvent] = []
        self._wave_time: float = 0.0
        self.total_kills: int = 0

        self._next_tower_id: int = 1
        self._next_enemy_id: int = 1
        self._next_projectile_id: int = 1

    @property
    def total_waves(self) -> int:
        return len(self.level.waves)

    @property
    def occupied_tiles(self) -> set[tuple[int, int]]:
        return {(tower.col, tower.row) for tower in self.towers}

    def can_place_tower(self, tower_type_id: str, col: int, row: int) -> bool:
        if self.status in (GameStatus.WON, GameStatus.LOST):
            return False
        tower_type = self.catalog.towers.get(tower_type_id)
        if tower_type is None:
            return False
        if self.gold < tower_type.cost:
            return False
        return self.path.is_buildable(
            col, row, self.level.cols, self.level.rows, self.occupied_tiles
        )

    def place_tower(self, tower_type_id: str, col: int, row: int) -> Tower:
        if not self.can_place_tower(tower_type_id, col, row):
            raise ValueError(
                f"Cannot place tower '{tower_type_id}' at ({col}, {row})."
            )
        tower_type = self.catalog.towers[tower_type_id]
        self.gold -= tower_type.cost
        tower = Tower(
            id=self._next_tower_id,
            tower_type=tower_type,
            col=col,
            row=row,
            position=grid_to_world(col, row, self.tile_size),
        )
        self._next_tower_id += 1
        self.towers.append(tower)
        return tower

    def start_next_wave(self) -> bool:
        if self.status != GameStatus.READY:
            return False
        if self.wave_index >= self.total_waves:
            return False

        wave = self.level.waves[self.wave_index]
        self._spawn_queue = []
        scheduled_time = 0.0
        for group in wave.groups:
            for _ in range(group.count):
                self._spawn_queue.append(
                    SpawnEvent(spawn_time=scheduled_time, enemy_id=group.enemy_id)
                )
                scheduled_time += group.interval

        self._wave_time = 0.0
        self.wave_index += 1
        self.status = GameStatus.WAVE_ACTIVE
        return True

    def tick(self, dt: float) -> None:
        if dt <= 0.0 or self.status != GameStatus.WAVE_ACTIVE:
            return

        self._wave_time += dt
        self._spawn_due_enemies()
        self._move_enemies(dt)

        if self.status == GameStatus.LOST:
            return

        self._update_towers(dt)
        gold_earned, kills = advance_projectiles(self.projectiles, self.enemies, dt)
        self.gold += gold_earned
        self.total_kills += kills

        self.enemies = [e for e in self.enemies if e.alive and not e.reached_goal]
        self.projectiles = [p for p in self.projectiles if p.active]

        if not self._spawn_queue and not self.enemies:
            self.projectiles.clear()
            if self.wave_index >= self.total_waves:
                self.status = GameStatus.WON
            else:
                self.status = GameStatus.READY

    def _spawn_due_enemies(self) -> None:
        while self._spawn_queue and self._spawn_queue[0].spawn_time <= self._wave_time:
            event = self._spawn_queue.pop(0)
            enemy_type = self.catalog.enemies[event.enemy_id]
            start_pos = self.path.position_at(0.0)
            enemy = Enemy(
                id=self._next_enemy_id,
                enemy_type=enemy_type,
                position=start_pos,
                hp=enemy_type.max_hp,
                max_hp=enemy_type.max_hp,
            )
            self._next_enemy_id += 1
            self.enemies.append(enemy)

    def _move_enemies(self, dt: float) -> None:
        for enemy in self.enemies:
            if not enemy.alive or enemy.reached_goal:
                continue
            update_enemy_status(enemy, dt)
            speed_px = (
                enemy.enemy_type.speed_tiles_per_sec
                * self.tile_size
                * enemy.slow_factor
            )
            enemy.progress += speed_px * dt
            if enemy.progress >= self.path.total_length:
                enemy.progress = self.path.total_length
                enemy.position = self.path.position_at(self.path.total_length)
                enemy.reached_goal = True
                self.lives = max(0, self.lives - enemy.enemy_type.life_cost)
                if self.lives == 0:
                    self.status = GameStatus.LOST
                    return
            else:
                enemy.position = self.path.position_at(enemy.progress)

    def _update_towers(self, dt: float) -> None:
        for tower in self.towers:
            tower.cooldown = max(0.0, tower.cooldown - dt)
            if tower.cooldown > 0.0:
                continue
            target = select_target(tower, self.enemies, self.tile_size)
            if target is None:
                continue
            self._fire_projectile(tower, target)
            tower.cooldown = 1.0 / tower.tower_type.fire_rate

    def _fire_projectile(self, tower: Tower, target: Enemy) -> None:
        t_type = tower.tower_type
        projectile = Projectile(
            id=self._next_projectile_id,
            source_tower_type=t_type,
            position=tower.position,
            target_enemy_id=target.id,
            last_target_position=target.position,
            speed=t_type.projectile_speed,
            damage=t_type.damage,
            splash_radius=t_type.splash_radius,
            slow_factor=t_type.slow_factor,
            slow_duration=t_type.slow_duration,
        )
        self._next_projectile_id += 1
        self.projectiles.append(projectile)
