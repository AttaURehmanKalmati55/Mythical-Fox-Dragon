import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
IMAGES_DIR = os.path.join(ASSETS_DIR, "images")

# Main character picture path
MAIN_CHARACTER_IMAGE = os.path.join(IMAGES_DIR, "kitsune_dragon.png")

# Local save file (Phase 1 local storage; Phase 4 mein cloud sync ke saath jurega)
SAVE_FILE = os.path.join(BASE_DIR, "local_save.json")

# Window settings
WIDTH = 960
HEIGHT = 640
FPS = 60
GAME_TITLE = "Kitsune-Dragon Companion"

# Colors
BG_DARK = (18, 22, 42)
BG_ACCENT = (42, 34, 68)
PANEL_BG = (28, 32, 56)
WHITE = (245, 246, 250)
GOLD = (255, 205, 70)
RED = (225, 75, 85)
GREEN = (72, 205, 125)
BLUE = (78, 172, 255)
PURPLE = (175, 108, 255)

# Default starting state for local game
DEFAULT_SAVE = {
    "name": "Kitsune-Dragon",
    "coins": 150,
    "gems": 10,
    "xp": 0,
    "level": 1,
    "hunger": 80.0,
    "happiness": 85.0,
    "energy": 80.0,
    "purity": 85.0,
    "equipped_skin": "kitsune_dragon.png",
}

