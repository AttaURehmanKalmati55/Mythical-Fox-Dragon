import math
import os
import sys
import pygame

from save_manager import load_game_data, save_game_data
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
    """Loads the Kitsune / Mythical Fox-Dragon picture cleanly with aspect ratio preserved."""
    if not os.path.exists(path):
        return None
    try:
        raw_img = pygame.image.load(path).convert_alpha()
        max_w, max_h = 330, 360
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


def draw_kitsune_main(surface, image, center_x, center_y, tick, mood_label):
    bob_y = math.sin(tick * 0.07) * 7
    draw_y = center_y + bob_y

    # Soft aura glow behind Kitsune-Dragon
    aura_radius = int(125 + math.sin(tick * 0.05) * 8)
    aura_surf = pygame.Surface((aura_radius * 2, aura_radius * 2), pygame.SRCALPHA)
    pygame.draw.circle(aura_surf, (130, 175, 255, 45), (aura_radius, aura_radius), aura_radius)
    surface.blit(aura_surf, (center_x - aura_radius, int(draw_y) - aura_radius))

    if image is not None:
        rect = image.get_rect(center=(center_x, int(draw_y)))
        surface.blit(image, rect)
    else:
        # Fallback placeholder if image file hasn't been placed yet
        pygame.draw.circle(surface, GOLD, (center_x, int(draw_y)), 75, width=3)
        missing_txt = SMALL_FONT.render("Put image at:", True, WHITE)
        path_txt = SMALL_FONT.render("assets/images/kitsune_dragon.png", True, GOLD)
        surface.blit(missing_txt, missing_txt.get_rect(center=(center_x, int(draw_y) - 10)))
        surface.blit(path_txt, path_txt.get_rect(center=(center_x, int(draw_y) + 12)))

    mood_surf = UI_FONT.render(f"Mood: {mood_label}", True, GOLD)
    surface.blit(mood_surf, mood_surf.get_rect(center=(center_x, int(draw_y) - 195)))
    return pygame.Rect(center_x - 150, int(draw_y) - 175, 300, 350)


def add_xp(state: dict, amount: int, status_holder: list):
    state["xp"] += amount
    needed = state["level"] * 100
    while state["xp"] >= needed:
        state["xp"] -= needed
        state["level"] += 1
        state["coins"] += 50
        status_holder[0] = f"Level Up! {state['name']} reached Lv.{state['level']} (+50 Coins)"
        needed = state["level"] * 100


def main():
    state = load_game_data()
    kitsune_img = load_kitsune_image(MAIN_CHARACTER_IMAGE)
    tick = 0
    status = [f"{state['name']} is ready! Click the Kitsune-Dragon or use buttons."]

    buttons = [
        {"label": "Feed (-15)", "rect": pygame.Rect(40, 565, 135, 46), "color": RED, "action": "feed"},
        {"label": "Bathe (-10)", "rect": pygame.Rect(190, 565, 135, 46), "color": BLUE, "action": "bathe"},
        {"label": "Rest (+Energy)", "rect": pygame.Rect(340, 565, 145, 46), "color": PURPLE, "action": "rest"},
        {"label": "Talk (Soon)", "rect": pygame.Rect(500, 565, 145, 46), "color": (60, 145, 145), "action": "talk"},
        {"label": "Save", "rect": pygame.Rect(660, 565, 115, 46), "color": GREEN, "action": "save"},
        {"label": "Quit", "rect": pygame.Rect(790, 565, 130, 46), "color": (110, 115, 140), "action": "quit"},
    ]

    while True:
        dt = clock.tick(FPS) / 1000.0
        tick += 1

        # Slow decay over time
        state["hunger"] = max(0.0, state["hunger"] - 0.7 * dt)
        state["happiness"] = max(0.0, state["happiness"] - 0.5 * dt)
        state["energy"] = max(0.0, state["energy"] - 0.5 * dt)
        state["purity"] = max(0.0, state["purity"] - 0.4 * dt)

        pet_hitbox = pygame.Rect(WIDTH // 2 - 150, HEIGHT // 2 - 175, 300, 350)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                save_game_data(state)
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = event.pos
                clicked_btn = None
                for btn in buttons:
                    if btn["rect"].collidepoint(pos):
                        clicked_btn = btn["action"]
                        break

                if clicked_btn == "feed":
                    if state["coins"] >= 15:
                        state["coins"] -= 15
                        state["hunger"] = min(100.0, state["hunger"] + 25.0)
                        state["happiness"] = min(100.0, state["happiness"] + 6.0)
                        add_xp(state, 20, status)
                        status[0] = f"{state['name']} enjoyed a feast! (+20 XP)"
                    else:
                        status[0] = "Not enough coins to feed!"

                elif clicked_btn == "bathe":
                    if state["coins"] >= 10:
                        state["coins"] -= 10
                        state["purity"] = min(100.0, state["purity"] + 30.0)
                        add_xp(state, 15, status)
                        status[0] = f"{state['name']} shines with pure aura! (+15 XP)"
                    else:
                        status[0] = "Not enough coins to bathe!"

                elif clicked_btn == "rest":
                    state["energy"] = min(100.0, state["energy"] + 25.0)
                    state["happiness"] = min(100.0, state["happiness"] + 5.0)
                    add_xp(state, 10, status)
                    status[0] = f"{state['name']} rested and recovered energy! (+10 XP)"

                elif clicked_btn == "talk":
                    status[0] = "Voice Mimic module is scheduled for Step 2!"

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
                    state["happiness"] = min(100.0, state["happiness"] + 5.0)
                    state["coins"] += 2
                    add_xp(state, 5, status)
                    status[0] = f"You petted {state['name']}! (+2 Coins, +5 XP)"

        if state["energy"] < 25:
            mood = "Sleepy"
        elif state["hunger"] < 25:
            mood = "Hungry"
        elif state["purity"] < 25:
            mood = "Needs Bath"
        elif state["happiness"] >= 75:
            mood = "Majestic & Happy"
        else:
            mood = "Calm & Curious"

        draw_background(screen)

        # Top HUD
        hud_text = TITLE_FONT.render(
            f"{state['name']}  |  Lv.{state['level']} (XP: {state['xp']}/{state['level']*100})  |  Coins: {state['coins']}  |  Gems: {state['gems']}",
            True,
            GOLD,
        )
        screen.blit(hud_text, (40, 20))

        # Left Needs Bars
        draw_stat_bar(screen, 40, 80, 210, 26, state["hunger"], RED, "Hunger")
        draw_stat_bar(screen, 40, 118, 210, 26, state["happiness"], GREEN, "Happiness")
        draw_stat_bar(screen, 40, 156, 210, 26, state["energy"], BLUE, "Energy")
        draw_stat_bar(screen, 40, 194, 210, 26, state["purity"], PURPLE, "Purity")

        # Center Kitsune / Mythical Fox-Dragon Picture
        pet_hitbox = draw_kitsune_main(
            screen,
            kitsune_img,
            WIDTH // 2 + 40,
            HEIGHT // 2 - 10,
            tick,
            mood,
        )

        # Status & Action Buttons
        status_surf = UI_FONT.render(status[0], True, WHITE)
        screen.blit(status_surf, (40, 528))

        for btn in buttons:
            pygame.draw.rect(screen, btn["color"], btn["rect"], border_radius=8)
            pygame.draw.rect(screen, WHITE, btn["rect"], width=2, border_radius=8)
            lbl = UI_FONT.render(btn["label"], True, WHITE)
            screen.blit(lbl, lbl.get_rect(center=btn["rect"].center))

        pygame.display.flip()


if __name__ == "__main__":
    main()
  
