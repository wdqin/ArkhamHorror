"""Validate the checked-in T04 pools and every choice path. Run with python3."""
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def validate_cards(iid, pool, catalog, sample):
    inv = catalog[iid]
    access = {faction: opt["level"]["max"] for opt in inv["deck_options"]
              for faction in opt["faction"] if opt["level"]["min"] == 0}
    required = pool["required_outside_30"]
    signatures = [required["signature"], required["signature_weakness"]]
    requirements = inv["deck_requirements"]
    check(access == pool["allowed_factions_max_level"], f"{iid}: class limits")
    check(set(signatures) == set(requirements["card"]) and requirements["size"] == 30
          and requirements["random"] == [{"target": "subtype", "value": "basicweakness"}]
          and required["random_basic_weakness_base"] == 1, f"{iid}: deck requirements")

    decks = [d for d in sample if d["investigator"] == iid]
    check(pool["sample_decks"] == len(decks), f"{iid}: sample denominator")
    counts = Counter()
    for deck in decks:
        codes = deck["matched_codes"]
        check(set(codes) <= pool["cards"].keys() and len(set(codes)) == len(codes),
              f"sample deck {deck['deck_id']}")
        counts.update(codes)

    for code, card in pool["cards"].items():
        check(re.fullmatch(r"[0-9]{5}", code) and code in catalog, f"unknown ID {code}")
        ref = catalog[code]
        factions = [ref[k] for k in ("faction_code", "faction2_code", "faction3_code") if ref.get(k)]
        legal = [f for f in factions if f in access and ref["xp"] <= access[f]]
        check(legal and card["deckbuilding_access"] == legal, f"{iid}/{code}: class or level")
        expected = {"name": ref["real_name"], "subtitle": ref.get("subname"), "level": ref["xp"],
                    "xp": ref["xp"], "factions": factions, "type": ref["type_code"],
                    "slot": ref.get("real_slot") or ref.get("slot"), "title_limit": ref["deck_limit"],
                    "myriad": ref["myriad"], "pack_code": ref["pack_code"],
                    "source": f"https://arkhamdb.com/card/{code}", "sample_decks_with_print": counts[code]}
        expected["traits"] = [t.strip() for t in ref.get("real_traits", "").split(".") if t.strip()]
        for key, value in expected.items():
            check(card[key] == value, f"{iid}/{code}: {key}")
        check(card["zone"] in ("core", "experimental") and card["role"].strip(), f"{iid}/{code}: design")
        check(card["type"] in ("asset", "event", "skill") and code not in signatures,
              f"{iid}/{code}: not a normal player card")
        excluded = ("restrictions", "permanent", "exceptional", "subtype_code", "bonded_to",
                    "customization_options", "double_sided")
        check(not any(ref.get(k) for k in excluded), f"{iid}/{code}: unsupported card")
        if card["myriad"]:
            check(card["xp"] == 0 and card["title_limit"] == 3, f"{code}: unsupported Myriad")
        else:
            check(card["title_limit"] == 2, f"{code}: unsupported deck limit")


def validate_schedule(pool):
    packs, cards, rounds = pool["packs"], pool["cards"], pool["round_offers"]
    check(len(rounds) == 10 and set(packs) == {k for row in rounds for k in row}, "schedule coverage")
    check(cards.keys() == {c for p in packs.values() for c in p["cards"]}, "pool coverage")
    for key, pack in packs.items():
        codes = pack["cards"]
        check(len(codes) == len(set(codes)) == 3 and pack["synergy"].strip(), f"{key}: triple")
        check(pack["xp"] == sum(cards[c]["xp"] for c in codes), f"{key}: XP")
    for i, row in enumerate(rounds, 1):
        check(len(row) == len({tuple(sorted(packs[k]["cards"])) for k in row}) == 3, f"round {i}: options")
        xp = sorted(packs[k]["xp"] for k in row)
        check(xp[0] == 0 and 1 <= xp[1] <= 2 and xp[2] >= 3, f"round {i}: XP bands")

    totals = Counter()
    titles = Counter()

    def visit(depth, xp):
        if depth == len(rounds):
            check(sum(titles.values()) == 30, "final deck size")
            totals[xp] += 1
            return
        for key in rounds[depth]:
            pack = packs[key]
            for code in pack["cards"]:
                card = cards[code]
                titles[card["name"]] += 1
                check(titles[card["name"]] <= card["title_limit"], f"round {depth+1}/{key}/{code}: title cap")
            new_xp = xp + pack["xp"]
            check(new_xp <= 49, f"round {depth+1}/{key}: standalone XP cap")
            visit(depth + 1, new_xp)
            titles.subtract(cards[c]["name"] for c in pack["cards"])

    visit(0, 0)
    paths = sum(totals.values())
    check(paths == 3**10, "incomplete enumeration")
    core = sum(c["zone"] == "core" for c in cards.values())
    print(f"{pool['name']}: versions={len(cards)} (core={core}, experimental={len(cards)-core}), "
          f"packs={len(packs)}, full_paths={paths}, dead_ends=0, size=30, XP={min(totals)}..{max(totals)}, "
          f"published_decks={pool['sample_decks']}")


def validate_feedback(case, pool, catalog):
    prior, rounds = case["witness_prior_picks"], pool["round_offers"]
    depth = len(prior)
    check(depth + 1 == case["round"] and all(k in rounds[i] for i, k in enumerate(prior)), "witness history")
    offers = rounds[depth]
    check(offers == case["offers"], "witness menu")
    selected = offers["ABC".index(case["choice"])]
    packs = pool["packs"]
    before = sum(packs[k]["xp"] for k in prior)
    after = before + packs[selected]["xp"]
    check(case["xp"] == [before, after] and case["extra_basic_weaknesses"] == [before//10, after//10],
          "witness XP/weaknesses")
    held = [catalog[c] for k in prior for c in packs[k]["cards"]]
    if case["investigator"] == "01001":
        check(sum("Weapon." in c.get("real_traits", "") for c in held) == 2
              and not any("Ally." in c.get("real_traits", "") for c in held)
              and not any("heal " in c.get("real_text", "").lower() for c in held)
              and pool["required_outside_30"]["signature"] == "01006", "Roland witness state")
    else:
        check(sum(c["real_name"] == "Old Book of Lore" for c in held) == 1
              and any(catalog[c]["real_name"] == "Old Book of Lore" for c in packs[selected]["cards"]),
              "Daisy witness state")
    print(f"{pool['name']} R{depth+1}: {offers} -> {case['choice']} ({selected}), "
          f"XP {before}->{after}, extra basic weaknesses {before//10}->{after//10}")


def main():
    data = read(HERE / "pool.json")
    rules = {"mode": "standalone", "taboo": False, "rounds": 10, "cards_per_pick": 3,
             "options_per_round": 3, "deck_size": 30, "max_xp": 49,
             "extra_basic_weakness_per_xp": 10, "xp_bands": [[0, 0], [1, 2], [3, 49]]}
    check(data["schema_version"] == 1 and data["rules"] == rules, "unsupported schema or rules")
    raw = (ROOT / data["catalog"]["path"]).read_bytes()
    blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    check(data["catalog"]["git_blob"] == blob, "catalog revision mismatch")
    catalog = {c["code"]: c for c in json.loads(raw)}
    published = read(HERE / "published-sample.json")
    decks = published["decks"]
    check(len({d["deck_id"] for d in decks}) == len(decks), "duplicate published deck")
    pools = data["investigators"]
    check(set(pools) == {"01001", "01002"}, "investigator IDs")
    print(f"Catalog {blob}: {len(set.union(*(set(p['cards']) for p in pools.values())))} distinct print IDs")
    for iid, pool in pools.items():
        validate_cards(iid, pool, catalog, decks)
        validate_schedule(pool)
    for case in read(HERE / "feedback.json")["cases"]:
        validate_feedback(case, pools[case["investigator"]], catalog)
    print("PASS")


if __name__ == "__main__":
    main()
