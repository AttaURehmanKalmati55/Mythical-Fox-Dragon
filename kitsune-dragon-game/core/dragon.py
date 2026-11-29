class KitsuneDragon:
    def __init__(self, state: dict):
        self.state = state
        self.mood = "Calm & Curious"
        self.anim_timer = 0.0
        self.reaction_text = ""
        self.reaction_timer = 0.0

    def update(self, dt: float):
        self.anim_timer += dt
        if self.reaction_timer > 0:
            self.reaction_timer = max(0.0, self.reaction_timer - dt)
            if self.reaction_timer == 0:
                self.reaction_text = ""

        self.state["hunger"] = max(0.0, self.state["hunger"] - 0.7 * dt)
        self.state["happiness"] = max(0.0, self.state["happiness"] - 0.5 * dt)
        self.state["energy"] = max(0.0, self.state["energy"] - 0.5 * dt)
        self.state["purity"] = max(0.0, self.state["purity"] - 0.4 * dt)

        self._update_mood()

    def _update_mood(self):
        if self.reaction_text:
            self.mood = self.reaction_text
        elif self.state["energy"] < 25:
            self.mood = "Sleepy"
        elif self.state["hunger"] < 25:
            self.mood = "Hungry"
        elif self.state["purity"] < 25:
            self.mood = "Needs Bath"
        elif self.state["happiness"] >= 75:
            self.mood = "Majestic & Happy"
        else:
            self.mood = "Calm & Curious"

    def set_reaction(self, text: str, duration: float = 2.0):
        self.reaction_text = text
        self.reaction_timer = duration
        self._update_mood()

    def add_xp(self, amount: int) -> str | None:
        self.state["xp"] += amount
        leveled_up = False
        needed = self.state["level"] * 100
        while self.state["xp"] >= needed:
            self.state["xp"] -= needed
            self.state["level"] += 1
            self.state["coins"] += 50
            leveled_up = True
            needed = self.state["level"] * 100

        if leveled_up:
            msg = f"Level Up! {self.state['name']} reached Lv.{self.state['level']} (+50 Coins)"
            self.set_reaction("Ascended!", 2.5)
            return msg
        return None

    def pet(self) -> str:
        self.state["happiness"] = min(100.0, self.state["happiness"] + 5.0)
        self.state["coins"] += 2
        level_msg = self.add_xp(5)
        self.set_reaction("Purr & Spark!", 1.5)
        if level_msg:
            return level_msg
        return f"You petted {self.state['name']}! (+2 Coins, +5 XP)"

    def feed(self, cost: int = 15) -> tuple[bool, str]:
        if self.state["coins"] < cost:
            return False, "Not enough coins to feed!"
        self.state["coins"] -= cost
        self.state["hunger"] = min(100.0, self.state["hunger"] + 25.0)
        self.state["happiness"] = min(100.0, self.state["happiness"] + 6.0)
        self.set_reaction("Yummy Ember!", 2.0)
        level_msg = self.add_xp(20)
        return True, level_msg or f"{self.state['name']} enjoyed a feast! (+20 XP)"

    def bathe(self, cost: int = 10) -> tuple[bool, str]:
        if self.state["coins"] < cost:
            return False, "Not enough coins to bathe!"
        self.state["coins"] -= cost
        self.state["purity"] = min(100.0, self.state["purity"] + 30.0)
        self.set_reaction("Crystal Pure!", 2.0)
        level_msg = self.add_xp(15)
        return True, level_msg or f"{self.state['name']} shines with pure aura! (+15 XP)"

    def rest(self) -> str:
        self.state["energy"] = min(100.0, self.state["energy"] + 25.0)
        self.state["happiness"] = min(100.0, self.state["happiness"] + 5.0)
        self.set_reaction("Zzz... Recharged", 2.0)
        level_msg = self.add_xp(10)
        return level_msg or f"{self.state['name']} rested and recovered energy! (+10 XP)"
  
