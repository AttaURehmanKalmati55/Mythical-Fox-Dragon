import os

# Window & Game Settings
WIDTH = 920
HEIGHT = 640
FPS = 60
GAME_TITLE = "Mythical Fox-Dragon: Spirit Companion & Arena"

# Assets
MAIN_CHARACTER_IMAGE = os.path.join("assets", "images", "kitsune_dragon.png")
SAVE_FILE_PATH = "local_save.json"

# Colors
BG_DARK = (14, 18, 36)
BG_ACCENT = (34, 24, 58)
PANEL_BG = (24, 28, 52)
WHITE = (245, 248, 255)
GOLD = (255, 204, 72)
RED = (225, 78, 88)
GREEN = (72, 205, 128)
BLUE = (76, 158, 255)
PURPLE = (165, 98, 245)

# Default Player & Companion Save State
DEFAULT_SAVE_DATA = {
    "name": "Kitsune-Dragon",
    "level": 1,
    "xp": 0,
    "coins": 150,
    "gems": 10,
    "hunger": 85.0,
    "happiness": 85.0,
    "energy": 85.0,
    "purity": 85.0,
    "unlocked_auras": ["moonlight_aura"],
    "equipped_aura": "moonlight_aura",
    "arena_high_score": 0,
}

# Supabase Cloud Server Settings
PLAYER_ID = "kitsune_player_01"
SUPABASE_URL = "https://baumunzdmvbrlcdkhyhxz.supabase.co"
SUPABASE_ANON_KEY = "sb_publishable_4J4hPFJlVCBf9P7xyGXgwA_jLVuYtkm"
