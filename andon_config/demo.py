"""One command: generate sample DB from config/andon.yaml and start the board."""
from pathlib import Path

from .board import create_app
from .generator import generate, load_config

ROOT = Path(__file__).resolve().parent.parent


def main():
    cfg = load_config(ROOT / "config" / "andon.yaml")
    db = generate(cfg, ROOT / "andon_config" / "andon.sqlite")
    print(f"config ok, db at {db}")
    create_app(db).run(port=5000)


if __name__ == "__main__":
    main()
