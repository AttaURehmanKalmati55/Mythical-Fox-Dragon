import json
import os
from settings import DEFAULT_SAVE, SAVE_FILE


def load_game_data() -> dict:
    data = dict(DEFAULT_SAVE)
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as file:
                saved = json.load(file)
                if isinstance(saved, dict):
                    data.update(saved)
        except (OSError, json.JSONDecodeError):
            pass
    return data


def save_game_data(data: dict) -> bool:
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)
        return True
    except OSError:
        return False
      
