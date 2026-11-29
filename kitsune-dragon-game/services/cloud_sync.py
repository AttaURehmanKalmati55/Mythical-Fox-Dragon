import http.client
import json
import socket
import ssl
import urllib.error
import urllib.parse
import urllib.request


class CloudServerSync:
    """Syncs player save state and fetches leaderboard rows from Supabase REST API."""

    def __init__(self, supabase_url: str, supabase_key: str, timeout: float = 10.0):
        self.base_url = (supabase_url or "").strip().rstrip("/")
        self.api_key = (supabase_key or "").strip()
        self.timeout = timeout
        self._resolved_ip = None

    @property
    def is_configured(self) -> bool:
        return bool(
            self.base_url
            and self.api_key
            and "YOUR_PROJECT_REF" not in self.base_url
            and "YOUR_SUPABASE_ANON_KEY" not in self.api_key
        )

    def _headers(self) -> dict:
        return {
            "apikey": self.api_key,
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Prefer": "resolution=merge-duplicates,return=representation",
        }

    def _resolve_via_doh(self, host: str) -> str | None:
        if self._resolved_ip:
            return self._resolved_ip

        doh_endpoints = [
            f"https://dns.google/resolve?name={urllib.parse.quote(host)}&type=A",
            f"https://cloudflare-dns.com/dns-query?name={urllib.parse.quote(host)}&type=A",
        ]
        for endpoint in doh_endpoints:
            try:
                req = urllib.request.Request(
                    endpoint,
                    headers={"Accept": "application/dns-json", "User-Agent": "MythicalFoxDragon/1.0"},
                )
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    payload = json.loads(resp.read().decode("utf-8"))
                for item in payload.get("Answer", []):
                    if item.get("type") == 1 and item.get("data"):
                        self._resolved_ip = item["data"].strip()
                        return self._resolved_ip
            except Exception:
                continue
        return None

    def _request_via_doh_ip(self, method: str, full_url: str, ip_addr: str, body: bytes | None = None):
        parsed = urllib.parse.urlparse(full_url)
        host = parsed.hostname
        port = parsed.port or (443 if parsed.scheme == "https" else 80)
        path = parsed.path or "/"
        if parsed.query:
            path = f"{path}?{parsed.query}"

        hdrs = self._headers()
        hdrs["Host"] = host

        if parsed.scheme == "https":
            context = ssl.create_default_context()
            raw_sock = socket.create_connection((ip_addr, port), timeout=self.timeout)
            sock = context.wrap_socket(raw_sock, server_hostname=host)
            conn = http.client.HTTPSConnection(host, port, timeout=self.timeout, context=context)
            conn.sock = sock
        else:
            conn = http.client.HTTPConnection(host, port, timeout=self.timeout)

        try:
            conn.request(method, path, body=body, headers=hdrs)
            resp = conn.getresponse()
            raw = resp.read().decode("utf-8", errors="replace")
            return resp.status, raw
        finally:
            conn.close()

    def _request(self, method: str, endpoint: str, body: bytes | None = None):
        url = f"{self.base_url}/rest/v1/{endpoint.lstrip('/')}"
        req = urllib.request.Request(url, data=body, headers=self._headers(), method=method)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                return resp.status, raw
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"HTTP {exc.code}: {detail}") from exc
        except urllib.error.URLError as exc:
            reason_str = str(exc.reason)
            if "No address associated with hostname" in reason_str or "Temporary failure in name resolution" in reason_str:
                parsed = urllib.parse.urlparse(url)
                ip_addr = self._resolve_via_doh(parsed.hostname)
                if ip_addr:
                    status, raw = self._request_via_doh_ip(method, url, ip_addr, body=body)
                    if 200 <= status < 300:
                        return status, raw
                    raise RuntimeError(f"HTTP {status}: {raw}")
            raise ConnectionError(f"Server connection issue: {exc.reason}") from exc

    def sync_player_profile(self, player_id: str, state: dict):
        if not self.is_configured:
            return False, "Cloud server not configured in settings.py yet (local save still works)."

        payload = {
            "player_id": player_id,
            "dragon_name": state.get("name", "Kitsune-Dragon"),
            "level": int(state.get("level", 1)),
            "xp": int(state.get("xp", 0)),
            "coins": int(state.get("coins", 0)),
            "gems": int(state.get("gems", 0)),
            "arena_high_score": int(state.get("arena_high_score", 0)),
            "equipped_aura": state.get("equipped_aura", "moonlight_aura"),
            "save_payload": state,
        }

        try:
            body = json.dumps([payload]).encode("utf-8")
            self._request("POST", "fox_dragon_players?on_conflict=player_id", body=body)
            return True, f"Synced '{payload['dragon_name']}' to cloud server!"
        except Exception as exc:
            return False, f"Cloud sync failed: {exc}"

    def fetch_leaderboard(self, limit: int = 10):
        if not self.is_configured:
            return False, []

        query = (
            "fox_dragon_players"
            "?select=player_id,dragon_name,level,coins,arena_high_score,equipped_aura,updated_at"
            "&order=arena_high_score.desc,level.desc"
            f"&limit={int(limit)}"
        )
        try:
            _, raw = self._request("GET", query)
            rows = json.loads(raw) if raw else []
            return True, rows
        except Exception:
            return False, []
            
