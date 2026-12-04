"""Audit one browser export and seat both decks in a NEW Easy Gathering game."""
import argparse
import hashlib
import json
import secrets
import sys
import time
from collections import Counter
from pathlib import Path
from urllib.request import Request, urlopen

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "t02"))
from smoke import setup_answer, snapshot

ROOT = HERE.parents[3]
IDS = ["01001", "01002"]


def load(path):
    return json.loads(path.read_text())


def audit(folder):
    pools = load(ROOT / "docs/epic-mode/data/t04/pool.json")["investigators"]
    catalog = {c["code"]: c for c in load(ROOT / "frontend/public/cards_en.json")}
    record = load(folder / "draft.json")
    assert record["baseline"] == "2991686e716efcaddf0ee87d8b0bd1d4c501e22b"
    assert len(record["picks"]) == 20
    weakness_bag = Counter({c["code"]: c["quantity"] for c in catalog.values() if c["pack_code"] == "core"
                            and c.get("subtype_code") == "basicweakness" and not c.get("restrictions")
                            and c["code"] != "01000"})
    checked = {}
    for pos, iid in enumerate(IDS):
        p = pools[iid]
        main, titles = Counter(), Counter()
        xp = 0
        for rnd, pick in enumerate(record["picks"][pos::2], 1):
            key = pick["pack"]
            assert (pick["investigator"], pick["round"]) == (iid, rnd)
            assert p["round_offers"][rnd-1]["ABC".index(pick["option"])] == key
            before = xp
            for code in p["packs"][key]["cards"]:
                c = catalog[code]
                factions = [c.get(k) for k in ("faction_code", "faction2_code", "faction3_code")]
                assert any(f in opt["faction"] and opt["level"]["min"] <= c["xp"] <= opt["level"]["max"]
                           for f in factions for opt in catalog[iid]["deck_options"])
                assert not c.get("restrictions") and not c.get("subtype_code")
                main[code] += 1
                titles[c["real_name"]] += 1
                assert titles[c["real_name"]] <= c["deck_limit"]
                xp += c["xp"]
            assert pick["xp"] == [before, xp] and pick["extra"] == [before//10, xp//10]
        assert main == record["mainDecks"][iid] and sum(main.values()) == 30 and xp <= 49
        drawn = record["draws"][iid]
        assert len(drawn) == 1 + xp//10
        for code in drawn:
            assert weakness_bag[code] > 0
            weakness_bag[code] -= 1
        signature_ids = list(catalog[iid]["deck_requirements"]["card"])
        expected = main + Counter(signature_ids) + Counter(drawn)
        path = folder / (iid + ".json")
        deck = load(path)
        assert deck["slots"] == expected and deck["xp"] == xp and deck["investigator_code"] == iid
        assert deck["investigator_name"] == p["name"] and deck["sideSlots"] == {} and deck["taboo_id"] is None
        checked[iid] = (deck, hashlib.sha256(path.read_bytes()).hexdigest())
    return checked


def enter(args, out):
    decks = audit(args.run)
    token = load(args.game_repo / "frontend/harness/.state.json")["token"]

    def request(method, path, body=None):
        req = Request(args.url + "/api/v1/arkham/" + path, method=method,
                      headers={"Authorization": "Token " + token, "Content-Type": "application/json"},
                      data=None if body is None else json.dumps(body).encode())
        with urlopen(req, timeout=30) as resp:
            raw = resp.read()
            return json.loads(raw) if raw else None

    def log(event, **data):
        print(json.dumps({"event": event, **data}, ensure_ascii=False), file=out, flush=True)
        print(event, flush=True)

    run_id = "T05 " + secrets.token_hex(5)
    names = {}
    for iid, (deck, digest) in decks.items():
        name = run_id + " " + deck["investigator_name"]
        names[iid] = name
        posted = request("POST", "decks", dict(deckId=run_id + "-" + iid, deckName=name, deckUrl=None, deckList=deck))
        saved = request("GET", "decks/" + posted["id"])["list"]
        actual = {k.removeprefix("c"): n for k, n in saved["slots"].items()}
        assert saved["investigator_code"].removeprefix("c") == iid and actual == deck["slots"]
        log("imported", iid=iid, deckId=posted["id"], exportSHA256=digest, apiSlots=actual)
    params = dict(campaignId=None, scenarioId="01104", difficulty="Easy", playerCount=2,
                  deckIds=[None, None], multiplayerVariant="Solo", campaignName=run_id,
                  includeTarotReadings=False, options=[])
    created = request("POST", "games", params)
    route = "games/" + created["id"]
    log("created", gameId=created["id"], git=created["git"], params=params, mode=list(created["mode"]))
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.chromium)
        page = browser.new_page(viewport={"width": 1500, "height": 950})
        page.goto(args.url, wait_until="domcontentloaded")
        page.evaluate("(t) => localStorage.setItem('arkham-token', t)", token)
        page.goto(args.url + "/#/" + route, wait_until="domcontentloaded")
        page.reload(wait_until="domcontentloaded")
        for iid, name in names.items():
            item = page.locator(".deck-item").filter(has=page.get_by_text(name, exact=True))
            item.locator(".deck-item-use").click()
            for _ in range(70):
                if "c" + iid in request("GET", route)["game"]["investigators"]:
                    break
                time.sleep(0.1)
            else:
                raise RuntimeError("Deck selection did not register: " + iid)
            if iid == IDS[0]:
                page.reload(wait_until="domcontentloaded")
        browser.close()
    for _ in range(20):
        response = request("GET", route)
        g = response["game"]
        pid, question = next(iter(g["question"].items()))
        if question["tag"] == "PlayerWindowChooseOne":
            break
        choice = setup_answer(question)
        log("setup", step=g["scenarioSteps"], prompt=question.get("label", question["tag"]), choice=choice)
        request("PUT", route, dict(tag="Answer", contents=dict(choice=choice, playerId=pid,
                                                               questionVersion=g["scenarioSteps"])))
    else:
        raise RuntimeError("First investigation phase was not reached")
    s = snapshot(response)
    assert s["gameId"] == created["id"] and s["round"] == 1 and s["phase"] == "InvestigationPhase"
    assert s["phaseStep"]["contents"] == "InvestigatorTakesActionStep"
    assert set(s["investigators"]) == {"c" + iid for iid in IDS}
    assert any(v["label"] == "study" and v["revealed"] for v in g["locations"].values())
    for iid, (deck, _) in decks.items():
        cards = g["mode"]["That"]["playerDecks"]["c" + iid]
        slots = Counter(c["cardCode"].removeprefix("c") for c in cards)
        assert slots == deck["slots"]
        log("inGameDeck", iid=iid, slots=slots, total=len(cards), match=True)
    log("first investigation", state=s, revealed="study", prompt=question["tag"])
    print("PASS", s["gameId"], s["phase"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--game-repo", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--url", default="http://127.0.0.1:3011")
    parser.add_argument("--chromium", default="/usr/bin/chromium")
    args = parser.parse_args()
    with args.out.open("x") as out:
        enter(args, out)
