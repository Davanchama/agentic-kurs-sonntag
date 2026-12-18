from __future__ import annotations

import tkinter as tk

from engine.game_state import GameState
from engine.models import Enemy, GameStatus, Tower
from engine.pathing import grid_to_world


class GameRenderer:
    def __init__(self, canvas: tk.Canvas) -> None:
        self.canvas = canvas

    def render(
        self,
        state: GameState,
        selected_tower_id: str | None = None,
        hover_tile: tuple[int, int] | None = None,
    ) -> None:
        self.canvas.delete("all")
        self._draw_grid(state)
        self._draw_path(state)
        self._draw_hover_preview(state, selected_tower_id, hover_tile)
        self._draw_towers(state)
        self._draw_enemies(state)
        self._draw_projectiles(state)
        self._draw_overlay(state)

    def _draw_grid(self, state: GameState) -> None:
        ts = state.tile_size
        for row in range(state.level.rows):
            for col in range(state.level.cols):
                x1, y1 = col * ts, row * ts
                x2, y2 = x1 + ts, y1 + ts
                fill = "#a5d6a7" if (row + col) % 2 == 0 else "#9ccc9e"
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=fill, outline="#8bc38e")

    def _draw_path(self, state: GameState) -> None:
        ts = state.tile_size
        for col, row in state.path.path_tiles:
            x1, y1 = col * ts, row * ts
            x2, y2 = x1 + ts, y1 + ts
            self.canvas.create_rectangle(
                x1, y1, x2, y2, fill="#e6cca0", outline="#d7b988"
            )

        start = state.path.world_points[0]
        goal = state.path.world_points[-1]
        self.canvas.create_text(
            start.x,
            start.y,
            text="START",
            fill="#5d4037",
            font=("TkDefaultFont", 8, "bold"),
        )
        self.canvas.create_text(
            goal.x,
            goal.y,
            text="BASE",
            fill="#b71c1c",
            font=("TkDefaultFont", 8, "bold"),
        )

    def _draw_hover_preview(
        self,
        state: GameState,
        selected_tower_id: str | None,
        hover_tile: tuple[int, int] | None,
    ) -> None:
        if selected_tower_id is None or hover_tile is None:
            return
        col, row = hover_tile
        if not (0 <= col < state.level.cols and 0 <= row < state.level.rows):
            return

        ts = state.tile_size
        can_build = state.can_place_tower(selected_tower_id, col, row)
        outline = "#1b5e20" if can_build else "#b71c1c"
        fill = "#c8e6c9" if can_build else "#ffcdd2"

        x1, y1 = col * ts, row * ts
        x2, y2 = x1 + ts, y1 + ts
        self.canvas.create_rectangle(
            x1 + 2, y1 + 2, x2 - 2, y2 - 2, fill=fill, outline=outline, width=2
        )

        tower_type = state.catalog.towers[selected_tower_id]
        center = grid_to_world(col, row, ts)
        radius = tower_type.range_tiles * ts
        self.canvas.create_oval(
            center.x - radius,
            center.y - radius,
            center.x + radius,
            center.y + radius,
            outline=outline,
            dash=(4, 4),
            width=1.5,
        )

    def _draw_towers(self, state: GameState) -> None:
        for tower in state.towers:
            self._draw_tower(tower, state.tile_size)

    def _draw_tower(self, tower: Tower, tile_size: int) -> None:
        cx, cy = tower.position.x, tower.position.y
        half = tile_size * 0.34
        color = tower.tower_type.color

        self.canvas.create_rectangle(
            cx - half,
            cy - half,
            cx + half,
            cy + half,
            fill="#eceff1",
            outline="#455a64",
            width=2,
        )

        if tower.tower_type.id == "arrow":
            self.canvas.create_polygon(
                cx,
                cy - half * 0.7,
                cx - half * 0.65,
                cy + half * 0.55,
                cx + half * 0.65,
                cy + half * 0.55,
                fill=color,
                outline="#1b5e20",
            )
        elif tower.tower_type.id == "cannon":
            r = half * 0.62
            self.canvas.create_oval(
                cx - r, cy - r, cx + r, cy + r, fill=color, outline="#7f0000", width=2
            )
        else:
            self.canvas.create_polygon(
                cx,
                cy - half * 0.72,
                cx + half * 0.72,
                cy,
                cx,
                cy + half * 0.72,
                cx - half * 0.72,
                cy,
                fill=color,
                outline="#0d47a1",
            )

    def _draw_enemies(self, state: GameState) -> None:
        for enemy in state.enemies:
            self._draw_enemy(enemy)

    def _draw_enemy(self, enemy: Enemy) -> None:
        cx, cy = enemy.position.x, enemy.position.y
        r = enemy.enemy_type.radius
        outline = "#00b0ff" if enemy.slow_timer > 0.0 else "#263238"
        outline_width = 2.5 if enemy.slow_timer > 0.0 else 1.5

        self.canvas.create_oval(
            cx - r,
            cy - r,
            cx + r,
            cy + r,
            fill=enemy.enemy_type.color,
            outline=outline,
            width=outline_width,
        )

        bar_width = r * 2.2
        bar_height = 4
        bar_x1 = cx - bar_width / 2
        bar_y1 = cy - r - 8
        hp_ratio = max(0.0, enemy.hp / enemy.max_hp)

        self.canvas.create_rectangle(
            bar_x1,
            bar_y1,
            bar_x1 + bar_width,
            bar_y1 + bar_height,
            fill="#b71c1c",
            outline="",
        )
        self.canvas.create_rectangle(
            bar_x1,
            bar_y1,
            bar_x1 + bar_width * hp_ratio,
            bar_y1 + bar_height,
            fill="#43a047",
            outline="",
        )

    def _draw_projectiles(self, state: GameState) -> None:
        for projectile in state.projectiles:
            cx, cy = projectile.position.x, projectile.position.y
            r = 5 if projectile.splash_radius > 0 else 4
            self.canvas.create_oval(
                cx - r,
                cy - r,
                cx + r,
                cy + r,
                fill=projectile.source_tower_type.color,
                outline="#ffffff",
                width=1,
            )

    def _draw_overlay(self, state: GameState) -> None:
        if state.status not in (GameStatus.WON, GameStatus.LOST):
            return

        width = state.level.cols * state.tile_size
        height = state.level.rows * state.tile_size
        cx, cy = width / 2, height / 2

        banner_color = "#1b5e20" if state.status == GameStatus.WON else "#b71c1c"
        title = "VICTORY!" if state.status == GameStatus.WON else "DEFEAT"
        subtitle = f"Enemies defeated: {state.total_kills}"

        self.canvas.create_rectangle(
            cx - 170,
            cy - 60,
            cx + 170,
            cy + 60,
            fill=banner_color,
            outline="#ffffff",
            width=3,
        )
        self.canvas.create_text(
            cx,
            cy - 14,
            text=title,
            fill="#ffffff",
            font=("TkDefaultFont", 22, "bold"),
        )
        self.canvas.create_text(
            cx,
            cy + 24,
            text=subtitle,
            fill="#eceff1",
            font=("TkDefaultFont", 11),
        )
