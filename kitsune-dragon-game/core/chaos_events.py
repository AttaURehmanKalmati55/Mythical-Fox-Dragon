import random


CHAOS_EVENTS = [
    {
        "id": "eclipse_surge",
        "title": "Eclipse Surge!",
        "desc": "Moonlight power spikes! +35 Coins, +25 XP, and +12 Happiness.",
        "coins": 35,
        "xp": 25,
        "happiness": 12.0,
        "mood": "Eclipse Unleashed!",
    },
    {
        "id": "fox_flame_frenzy",
        "title": "Fox-Flame Frenzy!",
        "desc": "Mystic flames erupt! +45 Coins, +30 XP, and -8 Energy.",
        "coins": 45,
        "xp": 30,
        "energy": -8.0,
        "mood": "Flame Frenzy!",
    },
    {
        "id": "spirit_blessing",
        "title": "Ancient Spirit Blessing!",
        "desc": "Pure spirit aura restores stats! +20 Coins, +20 XP, +15 Purity.",
        "coins": 20,
        "xp": 20,
        "purity": 15.0,
        "mood": "Spirit Blessed!",
    },
    {
        "id": "wild_trickster",
        "title": "Wild Kitsune Trickster!",
        "desc": "Chaotic fox magic hits! +50 Coins and +20 Happiness.",
        "coins": 50,
        "xp": 15,
        "happiness": 20.0,
        "mood": "Wild Trickster!",
    },
]


def trigger_chaos_event(dragon) -> str:
    event = random.choice(CHAOS_EVENTS)
    state = dragon.state

    state["coins"] += event.get("coins", 0)
    state["happiness"] = max(0.0, min(100.0, state["happiness"] + event.get("happiness", 0.0)))
    state["energy"] = max(0.0, min(100.0, state["energy"] + event.get("energy", 0.0)))
    state["purity"] = max(0.0, min(100.0, state["purity"] + event.get("purity", 0.0)))
    state["hunger"] = max(0.0, min(100.0, state["hunger"] + event.get("hunger", 0.0)))

    dragon.set_reaction(event["mood"], 2.5)
    lvl_msg = dragon.add_xp(event.get("xp", 15))
    if lvl_msg:
        return f"{event['title']} {lvl_msg}"
    return f"{event['title']} (+{event.get('coins', 0)} Coins, +{event.get('xp', 15)} XP)"
  
