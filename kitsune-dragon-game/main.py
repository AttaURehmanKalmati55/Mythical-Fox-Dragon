import math
import os
import sys
import pygame

from core import KitsuneDragon, VoiceMimic
from core.chaos_events import trigger_chaos_event
from core.quests import QuestManager
from save_manager import load_game_data, save_game_data
from scenes.arena_scene import SpiritBattleArena
from scenes.leaderboard_scene import LeaderboardScene
from scenes.shop_scene import ElementalShopScene, SHOP_ITEMS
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

TITLE_FONT = pygame.font.SysFont("arial", 22, bold=True)
UI_FONT = pygame.font.SysFont("arial", 16, bold=True)
SMALL_FONT = pygame.font.SysFont("arial", 14)


def load_kitsune_image(path: str):
    if not os.path.exists(path):
        return None
    try:
        raw_img = pygame.image.load(path).convert_alpha()
        max_w, max_h = 310, 320
        orig_w, orig_h = raw_img.get_size()
        scale = min(max_w / orig_w, max_h / orig_h)
        new_size = (max(1, int(orig_w * scale)), max(1, int(orig_h * scale)))
        return pygame.transform.smoothscale(raw_img, new_size)
    except pygame.error:
        return None


def get_equipped_aura_color(state: dict):
    equipped_id = state.get("equipped_aura", "moonlight_aura")
    for item in SHOP_ITEMS:
        if item.get("category") == "aura" and item.get("id") == equipped_id:
            return item.get("aura_color", (130, 175, 255, 55))
    return (130, 175, 255, 55)


def draw_background(surface):
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        r = int(BG_DARK[0] * (1 - ratio) + BG_ACCENT[0] * ratio)
        g = int(BG_DARK[1] * (1 - ratio) + BG_ACCENT[1] * ratio)
        b = int(BG_DARK[2] * (1 - ratio) + BG_ACCENT[2] * ratio)
        pygame.draw.line(surface, (r, g, b), (0, y), (WIDTH, y))


def draw_stat_bar(surface, x, y, w, h, value, color, label):
    pygame.draw.rect(surface, PANEL_BG, (x, y, w, h), border_radius=8)
    clamped = max(0.0, min(100.0, value))
    fill_w = int(w * (clamped / 100.0))
    if fill_w > 0:
        pygame.draw.rect(surface, color, (x, y, fill_w, h), border_radius=8)
    pygame.draw.rect(surface, WHITE, (x, y, w, h), width=1, border_radius=8)
    text = SMALL_FONT.render(f"{label}: {int(clamped)}%", True, WHITE)
    surface.blit(text, (x + 10, y + 4))


def draw_kitsune_main(surface, image, center_x, center_y, tick, mood_label, aura_color, talking=False):
    bob_y = math.sin(tick * 0.07) * 7
    if talking:
        bob_y += math.sin(tick * 0.45) * 6
    draw_y = center_y + bob_y

    aura_radius = int(125 + math.sin(tick * 0.05) * 8)
    aura_surf = pygame.Surface((aura_radius * 2, aura_radius * 2), pygame.SRCALPHA)
    pygame.draw.circle(aura_surf, aura_color, (aura_radius, aura_radius), aura_radius)
    surface.blit(aura_surf, (center_x - aura_radius, int(draw_y) - aura_radius))

    if image is not None:
        rect = image.get_rect(center=(center_x, int(draw_y)))
        surface.blit(image, rect)
    else:
        pygame.draw.circle(surface, GOLD, (center_x, int(draw_y)), 75, width=3)
        missing_txt = SMALL_FONT.render("Put image at:", True, WHITE)
        path_txt = SMALL_FONT.render("assets/images/kitsune_dragon.png", True, GOLD)
        surface.blit(missing_txt, missing_txt.get_rect(center=(center_x, int(draw_y) - 10)))
        surface.blit(path_txt, path_txt.get_rect(center=(center_x, int(draw_y) + 12)))

    mood_surf = UI_FONT.render(f"Mood: {mood_label}", True, GOLD)
    surface.blit(mood_surf, mood_surf.get_rect(center=(center_x, int(draw_y) - 175)))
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

    tick = 0
    status = [f"{state['name']} is online-ready! Arena, Shop, Leaderboard, or Cloud Sync."]

    buttons = [
        {"label": "Feed (-15)", "rect": pygame.Rect(35, 515, 145, 42), "color": RED, "action": "feed"},
        {"label": "Bathe (-10)", "rect": pygame.Rect(192, 515, 145, 42), "color": BLUE, "action": "bathe"},
        {"label": "Rest (+Energy)", "rect": pygame.Rect(349, 515, 165, 42), "color": PURPLE, "action": "rest"},
        {"label": "Talk / Mimic", "rect": pygame.Rect(526, 515, 175, 42), "color": (45, 145, 155), "action": "talk"},
        {"label": "Chaos Event", "rect": pygame.Rect(35, 570, 145, 44), "color": (195, 105, 35), "action": "chaos"},
        {"label": "Battle Arena", "rect": pygame.Rect(188, 570, 155, 44), "color": (155, 55, 145), "action": "arena"},
        {"label": "Shrine Shop", "rect": pygame.Rect(351, 570, 150, 44), "color": (40, 130, 200), "action": "shop"},
        {"label": "Leaderboard", "rect": pygame.Rect(509, 570, 150, 44), "color": (180, 135, 25), "action": "board"},
        {"label": "Cloud Sync", "rect": pygame.Rect(667, 570, 125, 44), "color": (35, 155, 115), "action": "sync"},
        {"label": "Quit", "rect": pygame.Rect(800, 570, 85, 44), "color": GREEN, "action": "quit"},
    ]

    def on_mimic_status(msg: str):
        status[0] = msg
        if "mimicking" in msg.lower():
            dragon.set_reaction("Mimicking!", 3.2)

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
                            f"Arena complete! +{active_scene.earned_coins} Coins, +{active_scene.earned_xp} XP (Best: {best})"
                        )
                        status[0] = f"{base_msg} | {q_msg}" if q_msg else base_msg
                    elif scene_mode == "shop":
                        status[0] = active_scene.message
                    elif scene_mode == "board":
                        status[0] = "Returned from Global Leaderboard."
                    active_scene = None
                    scene_mode = None
                continue

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = event.pos
                clicked_btn = None
                for btn in buttons:
                    if btn["rect"].collidepoint(pos):
                        clicked_btn = btn["action"]
                        break

                if clicked_btn == "feed":
                    ok, msg = dragon.feed(15)
                    q_msg = quests.record_progress("feed_3", 1) if ok else None
                    status[0] = f"{msg} | {q_msg}" if q_msg else msg

                elif clicked_btn == "bathe":
                    _, msg = dragon.bathe(10)
                    status[0] = msg

                elif clicked_btn == "rest":
                    status[0] = dragon.rest()

                elif clicked_btn == "talk":
                    mimic.record_and_mimic(
                        on_status=on_mimic_status,
                        on_finish=on_mimic_finish,
                    )

                elif clicked_btn == "chaos":
                    msg = trigger_chaos_event(dragon)
                    q_msg = quests.record_progress("chaos_2", 1)
                    status[0] = f"{msg} | {q_msg}" if q_msg else msg

                elif clicked_btn == "arena":
                    active_scene = SpiritBattleArena(dragon, sprite_img=kitsune_img)
                    scene_mode = "arena"
                    status[0] = "Entered Spirit Battle Arena!"

                elif clicked_btn == "shop":
                    active_scene = ElementalShopScene(dragon)
                    scene_mode = "shop"
                    status[0] = "Opened Mystic Shrine Shop!"

                elif clicked_btn == "board":
                    active_scene = LeaderboardScene(cloud, state)
                    scene_mode = "board"
                    status[0] = "Opened Global Spirit Leaderboard!"

                elif clicked_btn == "sync":
                    save_game_data(state)
                    _, sync_msg = cloud.sync_player_profile(player_id, state)
                    status[0] = sync_msg

                elif clicked_btn == "quit":
                    save_game_data(state)
                    cloud.sync_player_profile(player_id, state)
                    pygame.quit()
                    sys.exit()

                elif pet_hitbox.collidepoint(pos):
                    status[0] = dragon.pet()

        if active_scene is not None:
            if scene_mode == "arena":
                active_scene.update(dt, keys)
            active_scene.draw(screen)
            pygame.display.flip()
            continue

        dragon.update(dt)
        pet_hitbox = pygame.Rect(WIDTH // 2 + 55 - 145, HEIGHT // 2 - 25 - 155, 290, 310)

        draw_background(screen)

        hud_text = TITLE_FONT.render(
            f"{state['name']}  |  Lv.{state['level']} (XP: {state['xp']}/{state['level']*100})  |  Coins: {state['coins']}  |  Gems: {state['gems']}  |  Best: {state.get('arena_high_score', 0)}",
            True,
            GOLD,
        )
        screen.blit(hud_text, (40, 20))

        draw_stat_bar(screen, 40, 80, 210, 26, state["hunger"], RED, "Hunger")
        draw_stat_bar(screen, 40, 118, 210, 26, state["happiness"], GREEN, "Happiness")
        draw_stat_bar(screen, 40, 156, 210, 26, state["energy"], BLUE, "Energy")
        draw_stat_bar(screen, 40, 194, 210, 26, state["purity"], PURPLE, "Purity")

        aura_color = get_equipped_aura_color(state)
        pet_hitbox = draw_kitsune_main(
            screen,
            kitsune_img,
            WIDTH // 2 + 55,
            HEIGHT // 2 - 25,
            tick,
            dragon.mood,
            aura_color=aura_color,
            talking=mimic.is_busy,
        )

        status_surf = UI_FONT.render(status[0], True, WHITE)
        screen.blit(status_surf, (40, 482))

        for btn in buttons:
            pygame.draw.rect(screen, btn["color"], btn["rect"], border_radius=8)
            pygame.draw.rect(screen, WHITE, btn["rect"], width=2, border_radius=8)
            lbl = UI_FONT.render(btn["label"], True, WHITE)
            screen.blit(lbl, lbl.get_rect(center=btn["rect"].center))

        pygame.display.flip()


if __name__ == "__main__":
    main()
    
