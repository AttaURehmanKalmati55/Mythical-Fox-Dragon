DEFAULT_QUESTS = [
    {"id": "feed_3", "title": "Royal Feast: Feed 3 times", "target": 3, "progress": 0, "reward_gems": 5, "claimed": False},
    {"id": "arena_1", "title": "Spirit Warrior: Score 50+ in Arena", "target": 50, "progress": 0, "reward_gems": 10, "claimed": False},
    {"id": "chaos_2", "title": "Chaos Tamer: Trigger 2 Chaos Events", "target": 2, "progress": 0, "reward_gems": 8, "claimed": False},
]


class QuestManager:
    def __init__(self, state: dict):
        self.state = state
        if "quests" not in self.state or not isinstance(self.state["quests"], list):
            self.state["quests"] = [dict(q) for q in DEFAULT_QUESTS]

    def record_progress(self, quest_id: str, amount: int = 1, set_max: bool = False) -> str | None:
        for q in self.state["quests"]:
            if q["id"] == quest_id and not q["claimed"]:
                if set_max:
                    q["progress"] = max(q["progress"], amount)
                else:
                    q["progress"] += amount

                if q["progress"] >= q["target"]:
                    q["progress"] = q["target"]
                    q["claimed"] = True
                    gems = q["reward_gems"]
                    self.state["gems"] = self.state.get("gems", 0) + gems
                    return f"Quest Complete: {q['title']} (+{gems} Gems!)"
        return None
      
