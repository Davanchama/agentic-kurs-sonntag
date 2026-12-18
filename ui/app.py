from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from engine.game_state import GameState
from engine.models import GameCatalog, GameStatus
from engine.pathing import world_to_grid
from ui.renderer import GameRenderer

FPS = 30
FRAME_MS = int(1000 / FPS)
FIXED_DT = 1.0 / FPS


class TowerDefenseApp:
    def __init__(
        self,
        root: tk.Tk,
        catalog: GameCatalog,
        level_id: str | None = None,
    ) -> None:
        self.root = root
        self.catalog = catalog
        self.level_id = level_id
        self.state = GameState(catalog, level_id=level_id)

        self.selected_tower_id: str | None = next(iter(catalog.towers))
        self.hover_tile: tuple[int, int] | None = None

        self.root.title(f"Tower Defense - {self.state.level.name}")
        self.root.resizable(False, False)

        self._build_layout()
        self.renderer = GameRenderer(self.canvas)
        self._bind_events()
        self._refresh_hud()
        self._tick_loop()

    def _build_layout(self) -> None:
        hud = ttk.Frame(self.root, padding=(12, 8))
        hud.pack(fill=tk.X)

        self.gold_label = ttk.Label(hud, font=("TkDefaultFont", 11, "bold"))
        self.gold_label.pack(side=tk.LEFT, padx=(0, 18))

        self.lives_label = ttk.Label(hud, font=("TkDefaultFont", 11, "bold"))
        self.lives_label.pack(side=tk.LEFT, padx=(0, 18))

        self.wave_label = ttk.Label(hud, font=("TkDefaultFont", 11, "bold"))
        self.wave_label.pack(side=tk.LEFT, padx=(0, 18))

        self.status_label = ttk.Label(hud, font=("TkDefaultFont", 10))
        self.status_label.pack(side=tk.LEFT)

        self.restart_button = ttk.Button(hud, text="Restart", command=self._restart)
        self.restart_button.pack(side=tk.RIGHT, padx=(8, 0))

        self.wave_button = ttk.Button(
            hud, text="Start Wave", command=self._start_wave
        )
        self.wave_button.pack(side=tk.RIGHT)

        width = self.state.level.cols * self.state.tile_size
        height = self.state.level.rows * self.state.tile_size
        self.canvas = tk.Canvas(
            self.root,
            width=width,
            height=height,
            highlightthickness=0,
            bg="#81c784",
        )
        self.canvas.pack()

        toolbar = ttk.Frame(self.root, padding=(12, 8))
        toolbar.pack(fill=tk.X)

        ttk.Label(toolbar, text="Build:", font=("TkDefaultFont", 10, "bold")).pack(
            side=tk.LEFT, padx=(0, 10)
        )

        self.tower_buttons: dict[str, tk.Button] = {}
        for tower_type in self.catalog.towers.values():
            text = (
                f"{tower_type.name} ({tower_type.cost}g) | "
                f"DMG {int(tower_type.damage)}"
            )
            btn = tk.Button(
                toolbar,
                text=text,
                padx=10,
                pady=4,
                command=lambda tid=tower_type.id: self._select_tower(tid),
            )
            btn.pack(side=tk.LEFT, padx=(0, 8))
            self.tower_buttons[tower_type.id] = btn

        self._update_tower_button_styles()

    def _bind_events(self) -> None:
        self.canvas.bind("<Motion>", self._on_mouse_move)
        self.canvas.bind("<Leave>", self._on_mouse_leave)
        self.canvas.bind("<Button-1>", self._on_left_click)
        self.canvas.bind("<Button-3>", self._on_right_click)
        self.root.bind("<Escape>", lambda _event: self._select_tower(None))

    def _select_tower(self, tower_id: str | None) -> None:
        self.selected_tower_id = tower_id
        self._update_tower_button_styles()

    def _update_tower_button_styles(self) -> None:
        for tid, btn in self.tower_buttons.items():
            if tid == self.selected_tower_id:
                btn.config(relief=tk.SUNKEN, bg="#cfd8dc")
            else:
                btn.config(relief=tk.RAISED, bg="#f5f5f5")

    def _on_mouse_move(self, event: tk.Event) -> None:
        self.hover_tile = world_to_grid(event.x, event.y, self.state.tile_size)

    def _on_mouse_leave(self, _event: tk.Event) -> None:
        self.hover_tile = None

    def _on_left_click(self, event: tk.Event) -> None:
        if self.selected_tower_id is None:
            return
        col, row = world_to_grid(event.x, event.y, self.state.tile_size)
        if self.state.can_place_tower(self.selected_tower_id, col, row):
            self.state.place_tower(self.selected_tower_id, col, row)
            self._refresh_hud()

    def _on_right_click(self, _event: tk.Event) -> None:
        self._select_tower(None)

    def _start_wave(self) -> None:
        self.state.start_next_wave()
        self._refresh_hud()

    def _restart(self) -> None:
        self.state = GameState(self.catalog, level_id=self.level_id)
        self._refresh_hud()

    def _refresh_hud(self) -> None:
        self.gold_label.config(text=f"Gold: {self.state.gold}")
        self.lives_label.config(text=f"Lives: {self.state.lives}")
        self.wave_label.config(
            text=f"Wave: {self.state.wave_index}/{self.state.total_waves}"
        )

        status_text = {
            GameStatus.READY: "Place towers, then start the next wave.",
            GameStatus.WAVE_ACTIVE: "Wave in progress...",
            GameStatus.WON: "All waves cleared!",
            GameStatus.LOST: "Your base was overrun.",
        }[self.state.status]
        self.status_label.config(text=status_text)

        can_start = self.state.status == GameStatus.READY
        self.wave_button.config(state=tk.NORMAL if can_start else tk.DISABLED)

    def _tick_loop(self) -> None:
        self.state.tick(FIXED_DT)
        self._refresh_hud()
        self.renderer.render(self.state, self.selected_tower_id, self.hover_tile)
        self.root.after(FRAME_MS, self._tick_loop)


def run_game(catalog: GameCatalog, level_id: str | None = None) -> None:
    root = tk.Tk()
    TowerDefenseApp(root, catalog, level_id=level_id)
    root.mainloop()
