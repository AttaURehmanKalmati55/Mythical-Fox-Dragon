import math
import os
import sys
import pygame

from core import KitsuneDragon, VoiceMimic
from core.chaos_events import trigger_chaos_event
from save_manager import load_game_data, save_game_data
from scenes.arena_scene import SpiritBattleArena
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
UI_FONT = pygame.font.SysFont("arial", 17, bold=True)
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


def draw_kitsune_main(surface, image, center_x, center_y, tick, mood_label, talking=False):
    bob_y = math.sin(tick * 0.07) * 7
    if talking:
        bob_y += math.sin(tick * 0.45) * 6
    draw_y = center_y + bob_y

    aura_radius = int(120 + math.sin(tick * 0.05) * 8)
    aura_surf = pygame.Surface((aura_radius * 2, aura_radius * 2), pygame.SRCALPHA)
    pygame.draw.circle(aura_surf, (130, 175, 255, 45), (aura_radius, aura_radius), aura_radius)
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
    dragon = KitsuneDragon(state)
    mimic = VoiceMimic(duration=3.0, pitch_factor=1.35)
    kitsune_img = load_kitsune_image(MAIN_CHARACTER_IMAGE)
    arena = None

    tick = 0
    status = [f"{state['name']} is ready! Enter Battle Arena, trigger Chaos, or Talk."]

    # Row 1: Care & Voice
    # Row 2: Action Modes & System
    buttons = [
        {"label": "Feed (-15)", "rect": pygame.Rect(40, 515, 155, 42), "color": RED, "action": "feed"},
        {"label": "Bathe (-10)", "rect": pygame.Rect(210, 515, 155, 42), "color": BLUE, "action": "bathe"},
        {"label": "Rest (+Energy)", "rect": pygame.Rect(380, 515, 170, 42), "color": PURPLE, "action": "rest"},
        {"label": "Talk / Mimic", "rect": pygame.Rect(565, 515, 175, 42), "color": (45, 145, 155), "action": "talk"},
        {"label": "Chaos Event", "rect": pygame.Rect(40, 570, 185, 44), "color": (195, 105, 35), "action": "chaos"},
        {"label": "Battle Arena", "rect": pygame.Rect(240, 570, 200, 44), "color": (155, 55, 145), "action": "arena"},
        {"label": "Save", "rect": pygame.Rect(455, 570, 145, 44), "color": GREEN, "action": "save"},
        {"label": "Quit", "rect": pygame.Rect(615, 570, 145, 44), "color": (110, 115, 140), "action": "quit"},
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

            if arena is not None:
                result = arena.handle_event(event)
                if result == "exit":
                    status[0] = (
                        f"Arena complete! +{arena.earned_coins} Coins, +{arena.earned_xp} XP"
                    )
                    arena = None
                continue

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = event.pos
                clicked_btn = None
                for btn in buttons:
                    if btn["rect"].collidepoint(pos):
                        clicked_btn = btn["action"]
                        break

                if clicked_btn == "feed":
                    _, msg = dragon.feed(15)
                    status[0] = msg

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
                    status[0] = trigger_chaos_event(dragon)

                elif clicked_btn == "arena":
                    arena = SpiritBattleArena(dragon, sprite_img=kitsune_img)
                    status[0] = "Entered Spirit Battle Arena!"

                elif clicked_btn == "save":
                    if save_game_data(state):
                        status[0] = "Progress saved to local_save.json!"
                    else:
                        status[0] = "Could not save progress."

                elif clicked_btn == "quit":
                    save_game_data(state)
                    pygame.quit()
                    sys.exit()

                elif pet_hitbox.collidepoint(pos):
                    status[0] = dragon.pet()

        if arena is not None:
            arena.update(dt, keys)
            arena.draw(screen)
            pygame.display.flip()
            continue

        dragon.update(dt)
        pet_hitbox = pygame.Rect(WIDTH // 2 + 40 - 145, HEIGHT // 2 - 20 - 155, 290, 310)

        draw_background(screen)

        hud_text = TITLE_FONT.render(
            f"{state['name']}  |  Lv.{state['level']} (XP: {state['xp']}/{state['level']*100})  |  Coins: {state['coins']}  |  Gems: {state['gems']}",
            True,
            GOLD,
        )
        screen.blit(hud_text, (40, 20))

        draw_stat_bar(screen, 40, 80, 210, 26, state["hunger"], RED, "Hunger")
        draw_stat_bar(screen, 40, 118, 210, 26, state["happiness"], GREEN, "Happiness")
        draw_stat_bar(screen, 40, 156, 210, 26, state["energy"], BLUE, "Energy")
        draw_stat_bar(screen, 40, 194, 210, 26, state["purity"], PURPLE, "Purity")

        pet_hitbox = draw_kitsune_main(
            screen,
            kitsune_img,
            WIDTH // 2 + 55,
            HEIGHT // 2 - 25,
            tick,
            dragon.mood,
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
                           
