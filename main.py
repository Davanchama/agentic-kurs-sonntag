from pathlib import Path

from engine.config_loader import load_catalog
from ui.app import run_game


def main() -> None:
    config_dir = Path(__file__).resolve().parent / "config"
    catalog = load_catalog(config_dir)
    run_game(catalog)


if __name__ == "__main__":
    main()
