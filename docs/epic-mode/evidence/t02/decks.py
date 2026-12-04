"""T02 only. Check these two Chapter 1 decks against the pinned game's catalogue."""
import json
from collections import Counter
from pathlib import Path
from random import Random


def read(path):
    return json.loads(path.read_text())


def audit(repo, seed):
    front = Path(repo) / "frontend"
    cards = {c["code"]: c for c in read(front / "public/cards_en.json")}
    # One original Core Set weakness pool, with physical copy multiplicities.
    pool = sorted(c["code"] for c in cards.values()
                  if c["pack_code"] == "core" and c.get("subtype_code") == "basicweakness"
                  and c["code"] != "01000" for _ in range(c["quantity"]))
    assert len(pool) == 10
    draws = Random(seed).sample(pool, 2)
    result = []
    for fixture_id, original_weakness, draw in zip((20344, 101), ("01000", "01102"), draws):
        deck = read(front / f"harness/fixtures/decks/{fixture_id}.json")
        slots = deck["slots"]
        investigator = cards[deck["investigator_code"]]
        rules = investigator["deck_requirements"]
        signatures = rules["card"].keys()
        assert all(slots[code] == 1 for code in signatures)
        assert rules["random"] == [{"target": "subtype", "value": "basicweakness"}]
        assert slots.pop(original_weakness) == 1
        assert cards[draw]["subtype_code"] == "basicweakness" and not cards[draw].get("restrictions")
        slots[draw] = 1
        counts = Counter()
        xp = 0
        for code, n in slots.items():
            card = cards[code]
            assert type(n) is int and 0 < n <= card["deck_limit"]
            assert card["pack_code"] == "core"
            if code in signatures or code == draw:
                continue
            assert not card.get("restrictions") and not card.get("subtype_code")
            assert card["xp"] == 0
            assert any(card["faction_code"] in opt["faction"]
                       and opt["level"]["min"] <= card["xp"] <= opt["level"]["max"]
                       for opt in investigator["deck_options"])
            counts[card["real_name"]] += n
            assert counts[card["real_name"]] <= min(2, card["deck_limit"])
            xp += n * card["xp"]
        assert sum(counts.values()) == rules["size"] == 30
        assert xp == 0 and sum(slots.values()) == 33
        result.append((deck, draw, cards[draw]["name"]))
    return result
