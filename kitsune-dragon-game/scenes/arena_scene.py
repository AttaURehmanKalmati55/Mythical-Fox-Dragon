import math
import random
import pygame

from settings import BLUE, GOLD, GREEN, HEIGHT, PANEL_BG, PURPLE, RED, WHITE, WIDTH


class SpiritProjectile:
    def __init__(self, x, y, vx, vy):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.radius = 8

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt

    def draw(self, surf):
        pygame.draw.circle(surf, GOLD, (int(self.x), int(self.y)), self.radius + 4)
        pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), self.radius // 2 + 2)

    def offscreen(self):
        return self.x < -30 or self.x > WIDTH + 30 or self.y < -30 or self.y > HEIGHT + 30


class ShadowWisp:
    def __init__(self, x, y, vx, vy, hp=2):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.radius = 20
        self.hp = hp

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt

    def draw(self, surf, tick):
        pulse = math.sin(tick * 0.2) * 3
        pygame.draw.circle(surf, PURPLE, (int(self.x), int(self.y)), int(self.radius + pulse))
        pygame.draw.circle(surf, RED, (int(self.x), int(self.y)), 8)

    def offscreen(self):
        return self.x < -60 or self.x > WIDTH + 60 or self.y < -60 or self.y > HEIGHT + 60


class SpiritBattleArena:
    """Full action arena where Kitsune-Dragon fights shadow wisps and earns rewards."""

    def __init__(self, dragon, sprite_img=None):
        self.dragon = dragon
        self.sprite_img = sprite_img
        self.player_x = WIDTH * 0.25
        self.player_y = HEIGHT * 0.55
        self.speed = 320.0
        self.hp = 100
        self.score = 0
        self.combo = 0
        self.earned_coins = 0
        self.earned_xp = 0
        self.projectiles = []
        self.enemies = []
        self.spawn_timer = 0.0
        self.shoot_cooldown = 0.0
        self.tick = 0
        self.game_over = False

        self.title_font = pygame.font.SysFont("arial", 22, bold=True)
        self.ui_font = pygame.font.SysFont("arial", 17, bold=True)
        self.small_font = pygame.font.SysFont("arial", 14)
        self.exit_btn = pygame.Rect(WIDTH - 165, 18, 135, 42)

    def fire_spirit_blast(self, target_pos=None):
        if self.shoot_cooldown > 0 or self.game_over:
            return
        if target_pos:
            dx = target_pos[0] - self.player_x
            dy = target_pos[1] - self.player_y
            dist = math.hypot(dx, dy) or 1.0
            vx, vy = (dx / dist) * 560.0, (dy / dist) * 560.0
        else:
            vx, vy = 560.0, 0.0
        self.projectiles.append(SpiritProjectile(self.player_x + 25, self.player_y, vx, vy))
        self.shoot_cooldown = 0.22

    def spawn_enemy(self):
        side = random.choice(["right", "top", "bottom"])
        if side == "right":
            x = WIDTH + 25
            y = random.uniform(90, HEIGHT - 90)
        elif side == "top":
            x = random.uniform(WIDTH * 0.45, WIDTH - 50)
            y = 75
        else:
            x = random.uniform(WIDTH * 0.45, WIDTH - 50)
            y = HEIGHT - 35

        dx = self.player_x - x
        dy = self.player_y - y
        dist = math.hypot(dx, dy) or 1.0
        wave_speed = 145.0 + min(150.0, self.score * 1.5)
        vx = (dx / dist) * wave_speed
        vy = (dy / dist) * wave_speed
        hp = 2 if self.score >= 120 else 1
        self.enemies.append(ShadowWisp(x, y, vx, vy, hp=hp))

    def handle_event(self, event):
        """Returns 'exit' when player leaves the arena."""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.exit_btn.collidepoint(event.pos):
                return self._finish_and_exit()
            self.fire_spirit_blast(event.pos)

        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            self.fire_spirit_blast()

        return None

    def _finish_and_exit(self):
        self.dragon.state["coins"] += self.earned_coins
        self.dragon.add_xp(self.earned_xp)
        self.dragon.set_reaction("Arena Victor!" if not self.game_over else "Recovering...", 2.2)
        return "exit"

    def update(self, dt, keys):
        self.tick += 1
        if self.game_over:
            return

        self.shoot_cooldown = max(0.0, self.shoot_cooldown - dt)
        self.spawn_timer += dt
        spawn_interval = max(0.45, 1.25 - self.score * 0.008)
        if self.spawn_timer >= spawn_interval:
            self.spawn_timer = 0.0
            self.spawn_enemy()

        move_x = (1 if (keys[pygame.K_d] or keys[pygame.K_RIGHT]) else 0) - (
            1 if (keys[pygame.K_a] or keys[pygame.K_LEFT]) else 0
        )
        move_y = (1 if (keys[pygame.K_s] or keys[pygame.K_DOWN]) else 0) - (
            1 if (keys[pygame.K_w] or keys[pygame.K_UP]) else 0
        )
        if move_x != 0 and move_y != 0:
            inv = 1.0 / math.sqrt(2.0)
            move_x *= inv
            move_y *= inv

        self.player_x = max(55.0, min(WIDTH - 55.0, self.player_x + move_x * self.speed * dt))
        self.player_y = max(95.0, min(HEIGHT - 45.0, self.player_y + move_y * self.speed * dt))

        for proj in self.projectiles[:]:
            proj.update(dt)
            if proj.offscreen():
                self.projectiles.remove(proj)

        for enemy in self.enemies[:]:
            enemy.update(dt)
            if enemy.offscreen():
                self.enemies.remove(enemy)
                continue

            # Player collision check
            if math.hypot(enemy.x - self.player_x, enemy.y - self.player_y) < enemy.radius + 26:
                self.hp = max(0, self.hp - 20)
                self.combo = 0
                self.enemies.remove(enemy)
                if self.hp <= 0:
                    self.game_over = True
                continue

            # Projectile hit check
            for proj in self.projectiles[:]:
                if math.hypot(enemy.x - proj.x, enemy.y - proj.y) < enemy.radius + proj.radius:
                    self.projectiles.remove(proj)
                    enemy.hp -= 1
                    if enemy.hp <= 0:
                        self.enemies.remove(enemy)
                        self.combo += 1
                        bonus = min(10, self.combo)
                        self.score += 10 + bonus
                        self.earned_coins += 4 + (bonus // 2)
                        self.earned_xp += 6 + (bonus // 2)
                    break

    def draw(self, surf):
        surf.fill((16, 14, 34))

        # Top Arena HUD
        pygame.draw.rect(surf, PANEL_BG, (0, 0, WIDTH, 68))
        hud = self.title_font.render(
            f"SPIRIT BATTLE ARENA  |  Score: {self.score}  |  Combo: x{max(1, self.combo)}  |  +{self.earned_coins} Coins",
            True,
            GOLD,
        )
        surf.blit(hud, (25, 20))

        pygame.draw.rect(surf, RED, self.exit_btn, border_radius=8)
        pygame.draw.rect(surf, WHITE, self.exit_btn, width=2, border_radius=8)
        exit_lbl = self.ui_font.render("Finish & Exit", True, WHITE)
        surf.blit(exit_lbl, exit_lbl.get_rect(center=self.exit_btn.center))

        # HP Bar
        pygame.draw.rect(surf, PANEL_BG, (25, 78, 220, 22), border_radius=6)
        hp_w = int(220 * (self.hp / 100.0))
        if hp_w > 0:
            pygame.draw.rect(surf, GREEN if self.hp > 35 else RED, (25, 78, hp_w, 22), border_radius=6)
        pygame.draw.rect(surf, WHITE, (25, 78, 220, 22), width=1, border_radius=6)
        hp_txt = self.small_font.render(f"Spirit HP: {self.hp}%", True, WHITE)
        surf.blit(hp_txt, (34, 81))

        # Controls hint
        hint = self.small_font.render("Move: WASD / Arrows   |   Spirit Blast: Click or SPACE", True, BLUE)
        surf.blit(hint, (265, 81))

        # Kitsune-Dragon Fighter
        if self.sprite_img is not None:
            fighter_img = pygame.transform.smoothscale(self.sprite_img, (72, 78))
            surf.blit(fighter_img, fighter_img.get_rect(center=(int(self.player_x), int(self.player_y))))
        else:
            pygame.draw.circle(surf, GOLD, (int(self.player_x), int(self.player_y)), 24)

        for proj in self.projectiles:
            proj.draw(surf)

        for enemy in self.enemies:
            enemy.draw(surf, self.tick)

        if self.game_over:
            over_box = pygame.Rect(WIDTH // 2 - 220, HEIGHT // 2 - 90, 440, 180)
            pygame.draw.rect(surf, PANEL_BG, over_box, border_radius=12)
            pygame.draw.rect(surf, GOLD, over_box, width=2, border_radius=12)
            t1 = self.title_font.render("Battle Round Complete!", True, GOLD)
            t2 = self.ui_font.render(f"Score: {self.score}  |  Coins Earned: +{self.earned_coins}", True, WHITE)
            t3 = self.small_font.render("Click 'Finish & Exit' top-right to claim rewards.", True, GREEN)
            surf.blit(t1, t1.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 42)))
            surf.blit(t2, t2.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
            surf.blit(t3, t3.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 40)))
      
