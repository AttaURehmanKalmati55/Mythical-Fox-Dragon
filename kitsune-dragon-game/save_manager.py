import json
import os
from settings import DEFAULT_SAVE_DATA, SAVE_FILE_PATH


def load_game_data() -> dict:
    data = dict(DEFAULT_SAVE_DATA)
    if os.path.exists(SAVE_FILE_PATH):
        try:
            with open(SAVE_FILE_PATH, "r", encoding="utf-8") as file:
                saved = json.load(file)
            if isinstance(saved, dict):
                data.update(saved)
        except (OSError, json.JSONDecodeError):
            pass
    return data


def save_game_data(data: dict) -> bool:
    try:
        parent_dir = os.path.dirname(SAVE_FILE_PATH)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)
        with open(SAVE_FILE_PATH, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)
        return True
    except OSError:
        return False
        
