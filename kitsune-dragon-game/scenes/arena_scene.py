import math
import random
import pygame

from settings import BLUE, GOLD, GREEN, HEIGHT, PANEL_BG, PURPLE, RED, WHITE, WIDTH


class SpiritBattleArena:
    """Action arena with spirit waves, projectiles, and periodic Boss Waves."""

    def __init__(self, dragon, sprite_img=None):
        self.dragon = dragon
        self.state = dragon.state
        self.sprite_img = sprite_img

        self.title_font = pygame.font.SysFont("arial", 22, bold=True)
        self.ui_font = pygame.font.SysFont("arial", 16, bold=True)
        self.small_font = pygame.font.SysFont("arial", 14)

        self.exit_btn = pygame.Rect(WIDTH - 150, 16, 120, 40)

        self.player_x = WIDTH // 2
        self.player_y = HEIGHT - 115
        self.player_speed = 310.0
        self.player_hp = 100.0
        self.player_max_hp = 100.0

        self.score = 0
        self.earned_coins = 0
        self.earned_xp = 0
        self.wave = 1
        self.next_boss_score = 60

        self.player_shots = []      # [x, y, vy]
        self.enemies = []           # [x, y, vx, vy, hp]
        self.enemy_shots = []       # [x, y, vx, vy]
        self.boss = None            # dict when active

        self.shoot_cooldown = 0.0
        self.enemy_spawn_timer = 0.8
        self.boss_shot_timer = 1.4
        self.game_over = False
        self.banner_msg = "Spirit Arena Active! Arrow Keys / A-D to move, Space / Click to fire."
        self.banner_timer = 3.5

    def _spawn_enemy(self):
        speed_boost = min(140.0, (self.wave - 1) * 14.0)
        ex = random.randint(65, WIDTH - 65)
        ey = 88
        vx = random.choice([-1, 1]) * random.uniform(55.0, 115.0 + speed_boost * 0.35)
        vy = random.uniform(75.0, 125.0 + speed_boost)
        hp = 20 + (self.wave - 1) * 5
        self.enemies.append([ex, ey, vx, vy, hp])

    def _spawn_boss(self):
        max_hp = 140 + (self.wave - 1) * 45
        self.boss = {
            "name": f"Abyssal Kitsune-Lord (Wave {self.wave})",
            "x": float(WIDTH // 2),
            "y": 135.0,
            "vx": 135.0 + (self.wave - 1) * 15.0,
            "hp": float(max_hp),
            "max_hp": float(max_hp),
            "radius": 44,
        }
        self.enemies.clear()
        self.boss_shot_timer = 1.1
        self.banner_msg = f"BOSS WAVE! {self.boss['name']} has entered the arena!"
        self.banner_timer = 3.5

    def _fire_player_shot(self):
        if self.shoot_cooldown <= 0.0 and not self.game_over:
            self.player_shots.append([float(self.player_x), float(self.player_y - 26), -540.0])
            self.shoot_cooldown = 0.22

    def _fire_boss_volley(self):
        if not self.boss:
            return
        bx, by = self.boss["x"], self.boss["y"] + 28
        angles = [-0.32, -0.14, 0.0, 0.14, 0.32]
        speed = 255.0
        for ang in angles:
            vx = math.sin(ang) * speed
            vy = math.cos(ang) * speed
            self.enemy_shots.append([bx, by, vx, vy])

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.exit_btn.collidepoint(event.pos):
                return "exit"
            if not self.game_over:
                self.player_x = max(45, min(WIDTH - 45, event.pos[0]))
                self._fire_player_shot()

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return "exit"
            if event.key == pygame.K_SPACE and not self.game_over:
                self._fire_player_shot()

        return None

    def update(self, dt: float, keys):
        if self.game_over:
            return

        if self.banner_timer > 0.0:
            self.banner_timer = max(0.0, self.banner_timer - dt)

        self.shoot_cooldown = max(0.0, self.shoot_cooldown - dt)

        # Player horizontal movement
        move_dir = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            move_dir -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            move_dir += 1

        if move_dir != 0:
            self.player_x += move_dir * self.player_speed * dt
            self.player_x = max(45.0, min(float(WIDTH - 45), self.player_x))

        # Trigger Boss Wave at score threshold
        if self.boss is None and self.score >= self.next_boss_score:
            self._spawn_boss()

        # Spawn regular enemies when Boss is not active
        if self.boss is None:
            self.enemy_spawn_timer -= dt
            if self.enemy_spawn_timer <= 0.0:
                self._spawn_enemy()
                self.enemy_spawn_timer = max(0.45, 1.15 - (self.wave - 1) * 0.08)
        else:
            # Boss movement & attack pattern
            self.boss["x"] += self.boss["vx"] * dt
            if self.boss["x"] <= 85.0:
                self.boss["x"] = 85.0
                self.boss["vx"] = abs(self.boss["vx"])
            elif self.boss["x"] >= WIDTH - 85.0:
                self.boss["x"] = WIDTH - 85.0
                self.boss["vx"] = -abs(self.boss["vx"])

            self.boss_shot_timer -= dt
            if self.boss_shot_timer <= 0.0:
                self._fire_boss_volley()
                self.boss_shot_timer = max(0.75, 1.45 - (self.wave - 1) * 0.08)

        # Update player projectiles
        remaining_shots = []
        for sx, sy, vy in self.player_shots:
            sy += vy * dt
            if sy < 68:
                continue

            hit = False

            # Check hit against Boss
            if self.boss is not None:
                dx = sx - self.boss["x"]
                dy = sy - self.boss["y"]
                if (dx * dx + dy * dy) <= (self.boss["radius"] + 10) ** 2:
                    hit = True
                    self.boss["hp"] -= 20.0
                    self.score += 5
                    if self.boss["hp"] <= 0.0:
                        boss_coins = 45
                        boss_xp = 60
                        self.score += 25
                        self.earned_coins += boss_coins
                        self.earned_xp += boss_xp
                        self.state["coins"] = self.state.get("coins", 0) + boss_coins
                        self.dragon.add_xp(boss_xp)
                        self.wave += 1
                        self.next_boss_score += 75
                        self.boss = None
                        self.enemy_shots.clear()
                        self.banner_msg = f"BOSS DEFEATED! +{boss_coins} Coins, +{boss_xp} XP -> Wave {self.wave}!"
                        self.banner_timer = 4.0

            # Check hit against normal enemies
            if not hit:
                kept_enemies = []
                for enemy in self.enemies:
                    ex, ey, evx, evy, ehp = enemy
                    if abs(sx - ex) < 28 and abs(sy - ey) < 28:
                        hit = True
                        ehp -= 20
                        if ehp <= 0:
                            self.score += 10
                            self.earned_coins += 8
                            self.earned_xp += 12
                            self.state["coins"] = self.state.get("coins", 0) + 8
                            self.dragon.add_xp(12)
                        else:
                            kept_enemies.append([ex, ey, evx, evy, ehp])
                    else:
                        kept_enemies.append(enemy)
                self.enemies = kept_enemies

            if not hit:
                remaining_shots.append([sx, sy, vy])

        self.player_shots = remaining_shots

        # Update normal enemies
        still_enemies = []
        for ex, ey, evx, evy, ehp in self.enemies:
            ex += evx * dt
            ey += evy * dt
            if ex <= 40.0 or ex >= WIDTH - 40.0:
                evx = -evx
                ex = max(40.0, min(float(WIDTH - 40), ex))

            if abs(ex - self.player_x) < 34 and abs(ey - self.player_y) < 34:
                self._damage_player(16.0)
                continue

            if ey < HEIGHT - 20:
                still_enemies.append([ex, ey, evx, evy, ehp])
        self.enemies = still_enemies

        # Update boss projectiles
        kept_shots = []
        for px, py, pvx, pvy in self.enemy_shots:
            px += pvx * dt
            py += pvy * dt
            if 0 <= px <= WIDTH and 68 <= py <= HEIGHT - 15:
                if abs(px - self.player_x) < 26 and abs(py - self.player_y) < 26:
                    self._damage_player(12.0)
                    continue
                kept_shots.append([px, py, pvx, pvy])
        self.enemy_shots = kept_shots

    def _damage_player(self, amount: float):
        self.player_hp = max(0.0, self.player_hp - amount)
        if self.player_hp <= 0.0:
            self.game_over = True
            self.banner_msg = "Defeated in Arena! Click Back to claim rewards & sync."
            self.banner_timer = 999.0

    def draw(self, surf):
        surf.fill((15, 14, 34))
        pygame.draw.rect(surf, PANEL_BG, (0, 0, WIDTH, 68))

        hud = self.title_font.render(
            f"SPIRIT ARENA  |  Wave {self.wave}  |  Score: {self.score}  |  HP: {int(self.player_hp)}%",
            True,
            GOLD,
        )
        surf.blit(hud, (25, 20))

        pygame.draw.rect(surf, BLUE, self.exit_btn, border_radius=8)
        pygame.draw.rect(surf, WHITE, self.exit_btn, width=2, border_radius=8)
        exit_lbl = self.ui_font.render("Back", True, WHITE)
        surf.blit(exit_lbl, exit_lbl.get_rect(center=self.exit_btn.center))

        # Boss rendering & HP bar
        if self.boss is not None:
            bx, by = int(self.boss["x"]), int(self.boss["y"])
            r = self.boss["radius"]
            pygame.draw.circle(surf, (135, 30, 55), (bx, by), r + 8)
            pygame.draw.circle(surf, RED, (bx, by), r)
            pygame.draw.circle(surf, GOLD, (bx, by), r, width=2)

            boss_lbl = self.small_font.render(self.boss["name"], True, GOLD)
            surf.blit(boss_lbl, boss_lbl.get_rect(center=(bx, by - r - 24)))

            bar_w, bar_h = 220, 12
            bar_x = bx - bar_w // 2
            bar_y = by - r - 14
            pygame.draw.rect(surf, PANEL_BG, (bar_x, bar_y, bar_w, bar_h), border_radius=5)
            hp_ratio = max(0.0, self.boss["hp"] / self.boss["max_hp"])
            pygame.draw.rect(surf, RED, (bar_x, bar_y, int(bar_w * hp_ratio), bar_h), border_radius=5)
            pygame.draw.rect(surf, WHITE, (bar_x, bar_y, bar_w, bar_h), width=1, border_radius=5)

        # Normal enemies
        for ex, ey, _, _, _ in self.enemies:
            pygame.draw.circle(surf, PURPLE, (int(ex), int(ey)), 20)
            pygame.draw.circle(surf, WHITE, (int(ex), int(ey)), 20, width=2)

        # Boss projectiles
        for px, py, _, _ in self.enemy_shots:
            pygame.draw.circle(surf, RED, (int(px), int(py)), 7)
            pygame.draw.circle(surf, GOLD, (int(px), int(py)), 7, width=1)

        # Player shots
        for sx, sy, _ in self.player_shots:
            pygame.draw.circle(surf, GOLD, (int(sx), int(sy)), 6)

        # Player avatar
        px, py = int(self.player_x), int(self.player_y)
        if self.sprite_img is not None:
            mini = pygame.transform.smoothscale(self.sprite_img, (56, 56))
            surf.blit(mini, mini.get_rect(center=(px, py)))
        else:
            pygame.draw.circle(surf, GREEN, (px, py), 24)
            pygame.draw.circle(surf, WHITE, (px, py), 24, width=2)

        if self.banner_timer > 0.0:
            msg_color = GOLD if "BOSS" in self.banner_msg else WHITE
            msg_surf = self.ui_font.render(self.banner_msg, True, msg_color)
            surf.blit(msg_surf, (25, HEIGHT - 36))
        
