import math
import os
import sys
import pygame

from save_manager import load_game_data, save_game_data
from services.cloud_sync import CloudServerSync
from settings import (
    BG_ACCENT,
    BG_DARK,
    BLUE,
    FPS,
    GAME_TITLE,
    GOLD,
    GREEN,
    HEIGHT,
    MAIN_CHARACTER_IMAGE,
    PANEL_BG,
    PURPLE,
    RED,
    WHITE,
    WIDTH,
)

pygame.init()
pygame.font.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption(GAME_TITLE)
clock = pygame.time.Clock()


def _load_font(size: int, bold: bool = False) -> pygame.font.Font:
    try:
        return pygame.font.SysFont("arial", size, bold=bold)
    except Exception:
        return pygame.font.Font(None, size)


TITLE_FONT = _load_font(22, bold=True)
UI_FONT = _load_font(16, bold=True)
SMALL_FONT = _load_font(14, bold=False)


def load_kitsune_image(path: str):
    if not path:
        return None
    candidates = [path]
    if not os.path.isabs(path):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        candidates.append(os.path.join(base_dir, path))
    for candidate in candidates:
        if os.path.exists(candidate):
            try:
                img = pygame.image.load(candidate).convert_alpha()
                return pygame.transform.smoothscale(img, (210, 210))
            except Exception:
                pass
    return None


class KitsuneDragon:
    def __init__(self, state: dict):
        self.state = state
        self.state.setdefault("name", "Kitsune-Dragon")
        self.state.setdefault("level", 1)
        self.state.setdefault("xp", 0)
        self.state.setdefault("coins", 150)
        self.state.setdefault("gems", 10)
        self.state.setdefault("hunger", 85.0)
        self.state.setdefault("happiness", 85.0)
        self.state.setdefault("energy", 85.0)
        self.state.setdefault("purity", 85.0)
        self.state.setdefault("unlocked_auras", ["moonlight_aura"])
        self.state.setdefault("equipped_aura", "moonlight_aura")
        self.state.setdefault("arena_high_score", 0)
        self.mood = "Calm"
        self.reaction_text = ""
        self.reaction_timer = 0.0

    def set_reaction(self, text: str, duration: float = 2.0):
        self.reaction_text = text
        self.reaction_timer = duration

    def update(self, dt: float):
        if self.reaction_timer > 0:
            self.reaction_timer = max(0.0, self.reaction_timer - dt)
            if self.reaction_timer == 0:
                self.reaction_text = ""

        self.state["hunger"] = max(0.0, self.state["hunger"] - dt * 0.25)
        self.state["energy"] = max(0.0, self.state["energy"] - dt * 0.20)
        self.state["purity"] = max(0.0, self.state["purity"] - dt * 0.15)

        avg_stat = (
            self.state["hunger"]
            + self.state["happiness"]
            + self.state["energy"]
            + self.state["purity"]
        ) / 4.0
        if self.reaction_text:
            self.mood = self.reaction_text
        elif avg_stat >= 75:
            self.mood = "Radiant"
        elif avg_stat >= 45:
            self.mood = "Calm"
        else:
            self.mood = "Hungry / Tired"

    def add_xp(self, amount: int) -> str:
        self.state["xp"] = int(self.state.get("xp", 0)) + int(amount)
        messages = []
        while self.state["xp"] >= int(self.state["level"]) * 100:
            self.state["xp"] -= int(self.state["level"]) * 100
            self.state["level"] = int(self.state["level"]) + 1
            self.state["coins"] = int(self.state.get("coins", 0)) + 25
            messages.append(f"Level Up! Now Lv.{self.state['level']} (+25 Coins)")
        return " | ".join(messages)

    def feed(self, cost: int = 15):
        if int(self.state.get("coins", 0)) < cost:
            return False, "Not enough coins to feed!"
        self.state["coins"] = int(self.state["coins"]) - cost
        self.state["hunger"] = min(100.0, self.state["hunger"] + 20.0)
        self.state["happiness"] = min(100.0, self.state["happiness"] + 5.0)
        self.set_reaction("Yummy!", 1.8)
        lvl_msg = self.add_xp(10)
        msg = f"Fed spirit companion (-{cost} Coins, +Hunger)"
        return True, f"{msg} | {lvl_msg}" if lvl_msg else msg

    def bathe(self, cost: int = 10):
        if int(self.state.get("coins", 0)) < cost:
            return False, "Not enough coins for spirit bath!"
        self.state["coins"] = int(self.state["coins"]) - cost
        self.state["purity"] = min(100.0, self.state["purity"] + 25.0)
        self.state["happiness"] = min(100.0, self.state["happiness"] + 6.0)
        self.set_reaction("Sparkling!", 1.8)
        lvl_msg = self.add_xp(8)
        msg = f"Spirit bath complete (-{cost} Coins, +Purity)"
        return True, f"{msg} | {lvl_msg}" if lvl_msg else msg

    def rest(self) -> str:
        self.state["energy"] = min(100.0, self.state["energy"] + 25.0)
        self.state["happiness"] = min(100.0, self.state["happiness"] + 4.0)
        self.set_reaction("Refreshed!", 1.8)
        return "Spirit rested and recovered Energy (+25)."

    def pet(self) -> str:
        self.state["happiness"] = min(100.0, self.state["happiness"] + 5.0)
        self.set_reaction("Purr / Fox-Chime!", 1.5)
        return "You petted your Kitsune-Dragon (+5 Happiness)."


class QuestManager:
    def __init__(self, state: dict):
        self.state = state
        self.state.setdefault("quest_progress", {})

    def record_progress(self, quest_id: str, delta: int, set_max: bool = False) -> str:
        qp = self.state["quest_progress"]
        current = int(qp.get(quest_id, 0))
        new_val = max(current, int(delta)) if set_max else current + int(delta)
        qp[quest_id] = new_val
        if quest_id == "feed_3" and new_val >= 3:
            return "Quest done: Fed companion 3 times!"
        if quest_id == "chaos_2" and new_val >= 2:
            return "Quest done: Triggered 2 chaos events!"
        if quest_id == "arena_1" and new_val >= 50:
            return "Quest done: Scored 50+ in Battle Arena!"
        return ""


class VoiceMimic:
    def __init__(self, duration: float = 3.0, pitch_factor: float = 1.35):
        self.duration = duration
        self.pitch_factor = pitch_factor
        self.is_busy = False

    def record_and_mimic(self, on_status=None, on_finish=None):
        if self.is_busy:
            return
        self.is_busy = True
        if on_status:
            on_status("Mimicking spirit echo...")
        if on_finish:
            on_finish(True)
        self.is_busy = False


def trigger_chaos_event(dragon: KitsuneDragon) -> str:
    dragon.state["coins"] = int(dragon.state.get("coins", 0)) + 15
    dragon.state["happiness"] = min(100.0, dragon.state["happiness"] + 8.0)
    dragon.set_reaction("Chaos Spark!", 2.0)
    lvl_msg = dragon.add_xp(12)
    msg = "Foxfire Chaos Event! Found +15 Coins & +8 Happiness."
    return f"{msg} | {lvl_msg}" if lvl_msg else msg


def get_equipped_aura_color(state: dict):
    aura = state.get("equipped_aura", "moonlight_aura")
    palette = {
        "moonlight_aura": (120, 190, 255),
        "solar_dragon_aura": (255, 175, 55),
        "crimson_kitsune_aura": (245, 75, 110),
        "emerald_spirit_aura": (65, 220, 150),
    }
    return palette.get(aura, (120, 190, 255))


class SpiritBattleArena:
    def __init__(self, dragon: KitsuneDragon, sprite_img=None):
        self.dragon = dragon
        self.sprite_img = sprite_img
        self.score = 0
        self.earned_coins = 0
        self.earned_xp = 0
        self.back_rect = pygame.Rect(WIDTH - 140, 20, 115, 38)
        self.attack_rect = pygame.Rect(WIDTH // 2 - 110, HEIGHT - 120, 220, 48)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back_rect.collidepoint(event.pos):
                return "exit"
            if self.attack_rect.collidepoint(event.pos):
                self.score += 15
                self.earned_coins += 10
                self.earned_xp += 15
                self.dragon.state["coins"] = int(self.dragon.state.get("coins", 0)) + 10
                self.dragon.add_xp(15)
        return None

    def update(self, dt: float, keys=None):
        self.dragon.update(dt)

    def draw(self, surf: pygame.Surface):
        surf.fill(BG_DARK)
        title = TITLE_FONT.render("Spirit Battle Arena", True, GOLD)
        surf.blit(title, (30, 25))

        info = UI_FONT.render(
            f"Score: {self.score} | Earned: +{self.earned_coins} Coins, +{self.earned_xp} XP",
            True,
            WHITE,
        )
        surf.blit(info, (30, 80))

        if self.sprite_img is not None:
            rect = self.sprite_img.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20))
            surf.blit(self.sprite_img, rect)

        pygame.draw.rect(surf, PURPLE, self.attack_rect, border_radius=8)
        pygame.draw.rect(surf, WHITE, self.attack_rect, width=2, border_radius=8)
        atk_lbl = UI_FONT.render("Spirit Strike (+15)", True, WHITE)
        surf.blit(atk_lbl, atk_lbl.get_rect(center=self.attack_rect.center))

        pygame.draw.rect(surf, RED, self.back_rect, border_radius=8)
        pygame.draw.rect(surf, WHITE, self.back_rect, width=2, border_radius=8)
        back_lbl = UI_FONT.render("Exit Arena", True, WHITE)
        surf.blit(back_lbl, back_lbl.get_rect(center=self.back_rect.center))


class ElementalShopScene:
    def __init__(self, dragon: KitsuneDragon):
        self.dragon = dragon
        self.message = "Select an aura to equip or buy (50 Coins)."
        self.back_rect = pygame.Rect(WIDTH - 140, 20, 115, 38)
        self.items = [
            ("moonlight_aura", "Moonlight Aura", 0, pygame.Rect(40, 120, 320, 52)),
            ("solar_dragon_aura", "Solar Dragon Aura", 50, pygame.Rect(40, 190, 320, 52)),
            ("crimson_kitsune_aura", "Crimson Kitsune Aura", 50, pygame.Rect(40, 260, 320, 52)),
            ("emerald_spirit_aura", "Emerald Spirit Aura", 50, pygame.Rect(40, 330, 320, 52)),
        ]

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back_rect.collidepoint(event.pos):
                return "exit"
            unlocked = self.dragon.state.setdefault("unlocked_auras", ["moonlight_aura"])
            for aura_id, label, cost, rect in self.items:
                if rect.collidepoint(event.pos):
                    if aura_id in unlocked:
                        self.dragon.state["equipped_aura"] = aura_id
                        self.message = f"Equipped {label}!"
                    elif int(self.dragon.state.get("coins", 0)) >= cost:
                        self.dragon.state["coins"] = int(self.dragon.state["coins"]) - cost
                        unlocked.append(aura_id)
                        self.dragon.state["equipped_aura"] = aura_id
                        self.message = f"Unlocked & equipped {label}!"
                    else:
                        self.message = f"Need {cost} Coins for {label}."
        return None

    def update(self, dt: float, keys=None):
        self.dragon.update(dt)

    def draw(self, surf: pygame.Surface):
        surf.fill(BG_DARK)
        title = TITLE_FONT.render("Mystic Shrine Shop", True, GOLD)
        surf.blit(title, (30, 25))

        coins_txt = UI_FONT.render(f"Coins: {self.dragon.state.get('coins', 0)}", True, WHITE)
        surf.blit(coins_txt, (30, 75))

        unlocked = self.dragon.state.get("unlocked_auras", [])
        equipped = self.dragon.state.get("equipped_aura", "")

        for aura_id, label, cost, rect in self.items:
            pygame.draw.rect(surf, PANEL_BG, rect, border_radius=8)
            pygame.draw.rect(surf, GOLD if aura_id == equipped else WHITE, rect, width=2, border_radius=8)
            tag = "Equipped" if aura_id == equipped else ("Equip" if aura_id in unlocked else f"{cost} Coins")
            lbl = UI_FONT.render(f"{label} — {tag}", True, WHITE)
            surf.blit(lbl, lbl.get_rect(center=rect.center))

        msg_surf = SMALL_FONT.render(self.message, True, GOLD)
        surf.blit(msg_surf, (40, 415))

        pygame.draw.rect(surf, RED, self.back_rect, border_radius=8)
        pygame.draw.rect(surf, WHITE, self.back_rect, width=2, border_radius=8)
        back_lbl = UI_FONT.render("Back", True, WHITE)
        surf.blit(back_lbl, back_lbl.get_rect(center=self.back_rect.center))


class LeaderboardScene:
    def __init__(self, cloud: CloudServerSync, state: dict):
        self.cloud = cloud
        self.state = state
        self.back_rect = pygame.Rect(WIDTH - 140, 20, 115, 38)
        self.rows = []
        self.status_msg = "Loading leaderboard..."
        self._refresh()

    def _refresh(self):
        ok, rows = self.cloud.fetch_leaderboard(limit=10)
        if ok and rows:
            self.rows = rows
            self.status_msg = f"Showing top {len(rows)} spirits."
        else:
            self.rows = [
                {
                    "dragon_name": self.state.get("name", "Kitsune-Dragon"),
                    "level": self.state.get("level", 1),
                    "arena_high_score": self.state.get("arena_high_score", 0),
                }
            ]
            self.status_msg = "Offline / empty cloud board; showing local spirit."

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back_rect.collidepoint(event.pos):
                return "exit"
        return None

    def update(self, dt: float, keys=None):
        pass

    def draw(self, surf: pygame.Surface):
        surf.fill(BG_DARK)
        title = TITLE_FONT.render("Global Spirit Leaderboard", True, GOLD)
        surf.blit(title, (30, 25))

        st_surf = SMALL_FONT.render(self.status_msg, True, WHITE)
        surf.blit(st_surf, (30, 75))

        y = 115
        for idx, row in enumerate(self.rows[:10], start=1):
            line = (
                f"#{idx} {row.get('dragon_name', 'Spirit')} | "
                f"Lv.{row.get('level', 1)} | "
                f"Score: {row.get('arena_high_score', 0)}"
            )
            txt = UI_FONT.render(line, True, WHITE)
            surf.blit(txt, (35, y))
            y += 32

        pygame.draw.rect(surf, RED, self.back_rect, border_radius=8)
        pygame.draw.rect(surf, WHITE, self.back_rect, width=2, border_radius=8)
        back_lbl = UI_FONT.render("Back", True, WHITE)
        surf.blit(back_lbl, back_lbl.get_rect(center=self.back_rect.center))


def draw_background(surface: pygame.Surface):
    surface.fill(BG_DARK)
    pygame.draw.rect(surface, BG_ACCENT, pygame.Rect(20, 12, WIDTH - 40, 56), border_radius=10)
    pygame.draw.rect(surface, PANEL_BG, pygame.Rect(20, 72, 250, 165), border_radius=10)


def draw_stat_bar(surface: pygame.Surface, x: int, y: int, w: int, h: int, value: float, color, label: str):
    clamped = max(0.0, min(100.0, float(value)))
    pygame.draw.rect(surface, (45, 50, 70), pygame.Rect(x, y, w, h), border_radius=6)
    fill_w = int((clamped / 100.0) * w)
    if fill_w > 0:
        pygame.draw.rect(surface, color, pygame.Rect(x, y, fill_w, h), border_radius=6)
    pygame.draw.rect(surface, WHITE, pygame.Rect(x, y, w, h), width=1, border_radius=6)
    text = SMALL_FONT.render(f"{label}: {int(clamped)}%", True, WHITE)
    surface.blit(text, (x + 10, y + 4))


def draw_kitsune_main(surface: pygame.Surface, image, center_x: int, center_y: int, tick: int, mood_label: str, aura_color, talking: bool = False):
    bob_y = math.sin(tick * 0.07) * 7
    if talking:
        bob_y += math.sin(tick * 0.45) * 6
    draw_y = center_y + bob_y

    aura_radius = int(125 + math.sin(tick * 0.05) * 8)
    aura_surf = pygame.Surface((aura_radius * 2, aura_radius * 2), pygame.SRCALPHA)
    pygame.draw.circle(aura_surf, (*aura_color, 55), (aura_radius, aura_radius), aura_radius)
    surface.blit(aura_surf, (center_x - aura_radius, int(draw_y) - aura_radius))

    if image is not None:
        rect = image.get_rect(center=(center_x, int(draw_y)))
        surface.blit(image, rect)
    else:
        pygame.draw.circle(surface, GOLD, (center_x, int(draw_y)), 75, width=3)
        missing_txt = SMALL_FONT.render("Put image at:", True, GOLD)
        path_txt = SMALL_FONT.render("assets/images/kitsune_dragon.png", True, GOLD)
        surface.blit(missing_txt, missing_txt.get_rect(center=(center_x, int(draw_y) - 10)))
        surface.blit(path_txt, path_txt.get_rect(center=(center_x, int(draw_y) + 12)))

    mood_surf = UI_FONT.render(f"Mood: {mood_label}", True, GOLD)
    surface.blit(mood_surf, mood_surf.get_rect(center=(center_x, int(draw_y) - 125)))
    return pygame.Rect(center_x - 145, int(draw_y) - 155, 290, 310)


def main():
    state = load_game_data()
    state.setdefault("arena_high_score", 0)
    dragon = KitsuneDragon(state)
    quests = QuestManager(state)
    mimic = VoiceMimic(duration=3.0, pitch_factor=1.35)
    kitsune_img = load_kitsune_image(MAIN_CHARACTER_IMAGE)

    player_id = getattr(sys.modules.get("settings"), "PLAYER_ID", "kitsune_player_01")
    sb_url = getattr(sys.modules.get("settings"), "SUPABASE_URL", "")
    sb_key = getattr(sys.modules.get("settings"), "SUPABASE_ANON_KEY", "")
    cloud = CloudServerSync(supabase_url=sb_url, supabase_key=sb_key)

    active_scene = None
    scene_mode = None
    pet_hitbox = pygame.Rect(0, 0, 0, 0)

    tick = 0
    status = [f"{state['name']} is online-ready: Arena, Shop, Leaderboard, or Cloud Sync."]

    buttons = [
        {"label": "Feed (-15)", "rect": pygame.Rect(35, 515, 145, 42), "color": RED, "action": "feed"},
        {"label": "Bathe (-10)", "rect": pygame.Rect(192, 515, 145, 42), "color": BLUE, "action": "bathe"},
        {"label": "Rest (+Energy)", "rect": pygame.Rect(349, 515, 165, 42), "color": PURPLE, "action": "rest"},
        {"label": "Talk / Mimic", "rect": pygame.Rect(526, 515, 175, 42), "color": (45, 145, 155), "action": "talk"},
        {"label": "Chaos Event", "rect": pygame.Rect(35, 570, 145, 44), "color": (195, 105, 35), "action": "chaos"},
        {"label": "Battle Arena", "rect": pygame.Rect(192, 570, 155, 44), "color": (155, 55, 145), "action": "arena"},
        {"label": "Shrine Shop", "rect": pygame.Rect(359, 570, 150, 44), "color": (40, 130, 200), "action": "shop"},
        {"label": "Leaderboard", "rect": pygame.Rect(521, 570, 150, 44), "color": (180, 135, 25), "action": "board"},
        {"label": "Cloud Sync", "rect": pygame.Rect(683, 570, 125, 44), "color": (35, 155, 115), "action": "sync"},
        {"label": "Quit", "rect": pygame.Rect(713, 515, 95, 42), "color": GREEN, "action": "quit"},
    ]

    def on_mimic_status(msg: str):
        status[0] = msg
        if "mimicking" in msg.lower():
            dragon.set_reaction("Mimicking!", 2.2)

    def on_mimic_finish(success: bool):
        if success:
            state["happiness"] = min(100.0, state["happiness"] + 10.0)
            lvl_msg = dragon.add_xp(15)
            if lvl_msg:
                status[0] = lvl_msg

    while True:
        dt = clock.tick(FPS) / 1000.0
        tick += 1
        keys = pygame.key.get_pressed()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                save_game_data(state)
                pygame.quit()
                sys.exit()

            if active_scene is not None:
                result = active_scene.handle_event(event)
                if result == "exit":
                    if scene_mode == "arena":
                        best = max(state.get("arena_high_score", 0), active_scene.score)
                        state["arena_high_score"] = best
                        q_msg = quests.record_progress("arena_1", active_scene.score, set_max=True)
                        base_msg = (
                            f"Arena complete: +{active_scene.earned_coins} Coins, "
                            f"+{active_scene.earned_xp} XP (Best: {best})"
                        )
       
