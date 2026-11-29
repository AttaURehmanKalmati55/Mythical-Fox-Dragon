import pygame

from settings import BLUE, GOLD, GREEN, HEIGHT, PANEL_BG, PURPLE, RED, WHITE, WIDTH


SHOP_ITEMS = [
    {
        "id": "moonlight_aura",
        "name": "Moonlight Aura",
        "category": "aura",
        "cost_coins": 60,
        "aura_color": (135, 185, 255, 70),
        "desc": "Soft silver-blue spirit glow around Kitsune-Dragon.",
    },
    {
        "id": "ember_aura",
        "name": "Ember Flame Aura",
        "category": "aura",
        "cost_coins": 120,
        "aura_color": (255, 115, 55, 75),
        "desc": "Fierce fox-dragon flame glow for bold action.",
    },
    {
        "id": "celestial_aura",
        "name": "Celestial Gold Aura",
        "category": "aura",
        "cost_coins": 200,
        "aura_color": (255, 210, 75, 80),
        "desc": "Royal golden spirit aura for high-level companions.",
    },
    {
        "id": "moonlight_feast",
        "name": "Moonlight Feast (+45 Hunger)",
        "category": "consumable",
        "cost_coins": 25,
        "hunger": 45.0,
        "happiness": 12.0,
        "xp": 30,
        "desc": "Restores heavy hunger & happiness + grants 30 XP.",
    },
    {
        "id": "spirit_elixir",
        "name": "Spirit Elixir (Full Restore)",
        "category": "consumable",
        "cost_coins": 40,
        "hunger": 30.0,
        "happiness": 25.0,
        "energy": 40.0,
        "purity": 40.0,
        "xp": 35,
        "desc": "Boosts energy, purity, happiness & hunger + 35 XP.",
    },
]


class ElementalShopScene:
    def __init__(self, dragon):
        self.dragon = dragon
        self.state = dragon.state
        self.state.setdefault("unlocked_auras", ["moonlight_aura"])
        self.state.setdefault("equipped_aura", "moonlight_aura")

        self.title_font = pygame.font.SysFont("arial", 22, bold=True)
        self.ui_font = pygame.font.SysFont("arial", 16, bold=True)
        self.small_font = pygame.font.SysFont("arial", 13)

        self.back_btn = pygame.Rect(WIDTH - 155, 18, 125, 42)
        self.message = "Select an Aura or Power Item to unlock or equip."

        self.card_buttons = []
        start_y = 95
        for idx, item in enumerate(SHOP_ITEMS):
            y = start_y + idx * 82
            btn_rect = pygame.Rect(WIDTH - 215, y + 18, 175, 40)
            self.card_buttons.append((item, pygame.Rect(35, y, WIDTH - 70, 72), btn_rect))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            if self.back_btn.collidepoint(pos):
                return "exit"

            for item, _, btn_rect in self.card_buttons:
                if btn_rect.collidepoint(pos):
                    self._handle_item_action(item)
                    break
        return None

    def _handle_item_action(self, item: dict):
        unlocked = self.state["unlocked_auras"]

        if item["category"] == "aura":
            item_id = item["id"]
            if item_id in unlocked:
                self.state["equipped_aura"] = item_id
                self.dragon.set_reaction(f"{item['name']} Equipped!", 2.0)
                self.message = f"Equipped {item['name']}!"
                return

            if self.state["coins"] < item["cost_coins"]:
                self.message = f"Need {item['cost_coins']} Coins for {item['name']}."
                return

            self.state["coins"] -= item["cost_coins"]
            unlocked.append(item_id)
            self.state["equipped_aura"] = item_id
            self.dragon.set_reaction(f"{item['name']} Unlocked!", 2.2)
            self.message = f"Unlocked & equipped {item['name']}!"

        elif item["category"] == "consumable":
            if self.state["coins"] < item["cost_coins"]:
                self.message = f"Need {item['cost_coins']} Coins for {item['name']}."
                return

            self.state["coins"] -= item["cost_coins"]
            self.state["hunger"] = min(100.0, self.state["hunger"] + item.get("hunger", 0.0))
            self.state["happiness"] = min(100.0, self.state["happiness"] + item.get("happiness", 0.0))
            self.state["energy"] = min(100.0, self.state["energy"] + item.get("energy", 0.0))
            self.state["purity"] = min(100.0, self.state["purity"] + item.get("purity", 0.0))
            self.dragon.set_reaction("Powered Up!", 2.0)
            lvl_msg = self.dragon.add_xp(item.get("xp", 20))
            self.message = lvl_msg or f"Used {item['name']}!"

    def draw(self, surf):
        surf.fill((18, 16, 36))
        pygame.draw.rect(surf, PANEL_BG, (0, 0, WIDTH, 68))

        header = self.title_font.render(
            f"MYSTIC SHRINE SHOP  |  Coins: {self.state['coins']}  |  Gems: {self.state['gems']}",
            True,
            GOLD,
        )
        surf.blit(header, (28, 20))

        pygame.draw.rect(surf, BLUE, self.back_btn, border_radius=8)
        pygame.draw.rect(surf, WHITE, self.back_btn, width=2, border_radius=8)
        back_lbl = self.ui_font.render("Back to Game", True, WHITE)
        surf.blit(back_lbl, back_lbl.get_rect(center=self.back_btn.center))

        unlocked = self.state.get("unlocked_auras", [])
        equipped = self.state.get("equipped_aura", "moonlight_aura")

        for item, card_rect, btn_rect in self.card_buttons:
            pygame.draw.rect(surf, PANEL_BG, card_rect, border_radius=10)
            pygame.draw.rect(surf, (80, 90, 130), card_rect, width=1, border_radius=10)

            name_txt = self.ui_font.render(item["name"], True, GOLD)
            desc_txt = self.small_font.render(item["desc"], True, WHITE)
            surf.blit(name_txt, (card_rect.x + 16, card_rect.y + 12))
            surf.blit(desc_txt, (card_rect.x + 16, card_rect.y + 38))

            if item["category"] == "aura":
                if equipped == item["id"]:
                    btn_label, btn_color = "Equipped", GREEN
                elif item["id"] in unlocked:
                    btn_label, btn_color = "Equip", BLUE
                else:
                    btn_label, btn_color = f"Buy ({item['cost_coins']})", PURPLE
            else:
                btn_label, btn_color = f"Use ({item['cost_coins']})", RED

            pygame.draw.rect(surf, btn_color, btn_rect, border_radius=8)
            pygame.draw.rect(surf, WHITE, btn_rect, width=2, border_radius=8)
            btn_txt = self.ui_font.render(btn_label, True, WHITE)
            surf.blit(btn_txt, btn_txt.get_rect(center=btn_rect.center))

        msg_surf = self.ui_font.render(self.message, True, GREEN)
        surf.blit(msg_surf, (35, HEIGHT - 34))
          
