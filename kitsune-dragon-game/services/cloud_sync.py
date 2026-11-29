import json
import os
import urllib.error
import urllib.request


class CloudServerSync:
    """Connects Mythical Fox-Dragon to a Supabase REST backend for cloud saves & leaderboards."""

    def __init__(self, supabase_url: str = "", supabase_key: str = ""):
        self.url = (supabase_url or os.getenv("SUPABASE_URL", "")).rstrip("/")
        self.key = supabase_key or os.getenv("SUPABASE_ANON_KEY", "")
        self.online = bool(self.url and self.key)

    def _headers(self, prefer: str = "return=representation") -> dict:
        return {
            "apikey": self.key,
            "Authorization": f"Bearer {self.key}",
            "Content-Type": "application/json",
            "Prefer": prefer,
        }

    def sync_player_profile(self, player_id: str, state: dict) -> tuple[bool, str]:
        if not self.online:
            return False, "Server keys pending: add SUPABASE_URL & SUPABASE_ANON_KEY in settings.py."

        endpoint = f"{self.url}/rest/v1/fox_dragon_players?on_conflict=player_id"
        payload = {
            "player_id": player_id,
            "dragon_name": state.get("name", "Kitsune-Dragon"),
            "level": int(state.get("level", 1)),
            "xp": int(state.get("xp", 0)),
            "coins": int(state.get("coins", 0)),
            "gems": int(state.get("gems", 0)),
            "equipped_aura": state.get("equipped_aura", "moonlight_aura"),
            "arena_high_score": int(state.get("arena_high_score", 0)),
        }

        req = urllib.request.Request(
            endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers=self._headers("resolution=merge-duplicates,return=representation"),
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=6) as resp:
                if 200 <= resp.status < 300:
                    return True, "Cloud Server Synced! Profile & score live."
                return False, f"Server returned status {resp.status}"
        except urllib.error.URLError as exc:
            return False, f"Server connection issue: {exc.reason}"

    def fetch_leaderboard(self, limit: int = 5) -> tuple[bool, list]:
        if not self.online:
            return False, []

        endpoint = (
            f"{self.url}/rest/v1/fox_dragon_players"
            f"?select=dragon_name,level,arena_high_score,coins&order=arena_high_score.desc,level.desc&limit={limit}"
        )
        req = urllib.request.Request(endpoint, headers=self._headers(), method="GET")
        try:
            with urllib.request.urlopen(req, timeout=6) as resp:
                rows = json.loads(resp.read().decode("utf-8"))
                return True, rows if isinstance(rows, list) else []
        except (urllib.error.URLError, json.JSONDecodeError):
            return False, []
          
