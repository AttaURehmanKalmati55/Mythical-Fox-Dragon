import pygame

from settings import BLUE, GOLD, GREEN, HEIGHT, PANEL_BG, PURPLE, WHITE, WIDTH


class LeaderboardScene:
    """Displays top Fox-Dragon players fetched from the Supabase cloud backend."""

    def __init__(self, cloud_sync, current_state: dict):
        self.cloud = cloud_sync
        self.current_state = current_state
        self.rows = []
        self.status_msg = "Loading global leaderboard..."

        self.title_font = pygame.font.SysFont("arial", 22, bold=True)
        self.ui_font = pygame.font.SysFont("arial", 16, bold=True)
        self.small_font = pygame.font.SysFont("arial", 14)

        self.back_btn = pygame.Rect(WIDTH - 150, 18, 120, 42)
        self.refresh_btn = pygame.Rect(WIDTH - 285, 18, 120, 42)
        self.refresh_leaderboard()

    def refresh_leaderboard(self):
        ok, data = self.cloud.fetch_leaderboard(limit=7)
        if ok:
            self.rows = data
            if self.rows:
                self.status_msg = f"Live from Cloud Server ({len(self.rows)} top spirits)"
            else:
                self.status_msg = "Connected! Sync your profile to claim #1 spot."
        else:
            self.rows = []
            self.status_msg = "Could not load leaderboard (check connection)."

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            if self.back_btn.collidepoint(pos):
                return "exit"
            if self.refresh_btn.collidepoint(pos):
                self.status_msg = "Refreshing leaderboard..."
                self.refresh_leaderboard()
        return None

    def draw(self, surf):
        surf.fill((16, 15, 34))
        pygame.draw.rect(surf, PANEL_BG, (0, 0, WIDTH, 68))

        header = self.title_font.render("GLOBAL SPIRIT LEADERBOARD", True, GOLD)
        surf.blit(header, (28, 20))

        pygame.draw.rect(surf, PURPLE, self.refresh_btn, border_radius=8)
        pygame.draw.rect(surf, WHITE, self.refresh_btn, width=2, border_radius=8)
        ref_lbl = self.ui_font.render("Refresh", True, WHITE)
        surf.blit(ref_lbl, ref_lbl.get_rect(center=self.refresh_btn.center))

        pygame.draw.rect(surf, BLUE, self.back_btn, border_radius=8)
        pygame.draw.rect(surf, WHITE, self.back_btn, width=2, border_radius=8)
        back_lbl = self.ui_font.render("Back", True, WHITE)
        surf.blit(back_lbl, back_lbl.get_rect(center=self.back_btn.center))

        table_box = pygame.Rect(35, 88, WIDTH - 70, HEIGHT - 140)
        pygame.draw.rect(surf, PANEL_BG, table_box, border_radius=12)
        pygame.draw.rect(surf, (80, 90, 130), table_box, width=1, border_radius=12)

        col_headers = self.ui_font.render(
            "Rank      Dragon / Player             Level        Arena High Score        Coins",
            True,
            GOLD,
        )
        surf.blit(col_headers, (55, 105))
        pygame.draw.line(surf, (70, 80, 120), (50, 134), (WIDTH - 50, 134), width=1)

        if not self.rows:
            empty_txt = self.ui_font.render(
                f"Your Current Best: {self.current_state.get('arena_high_score', 0)}  |  Hit Cloud Sync in game to publish!",
                True,
                WHITE,
            )
            surf.blit(empty_txt, empty_txt.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 15)))
        else:
            for idx, entry in enumerate(self.rows[:7]):
                y = 152 + idx * 46
                name = str(entry.get("dragon_name", "Kitsune-Dragon"))[:22]
                lvl = entry.get("level", 1)
                score = entry.get("arena_high_score", 0)
                coins = entry.get("coins", 0)

                row_color = GOLD if idx == 0 else WHITE
                row_txt = self.ui_font.render(
                    f"#{idx + 1:<7} {name:<24} Lv.{lvl:<9} {score:<21} {coins}",
                    True,
                    row_color,
                )
                surf.blit(row_txt, (55, y))

        status_surf = self.small_font.render(self.status_msg, True, GREEN)
        surf.blit(status_surf, (35, HEIGHT - 34))
      
