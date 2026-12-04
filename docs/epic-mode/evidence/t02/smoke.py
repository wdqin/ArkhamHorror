"""Run from the evidence directory against the original game. Always creates a fresh game."""
import argparse
import json
import secrets
import time
from collections import Counter
from pathlib import Path
from urllib.request import Request, urlopen

from playwright.sync_api import expect, sync_playwright

from decks import audit, read


def snapshot(response):
    g = response["game"]
    scenario = g["mode"]["That"]
    assert set(g["mode"]) == {"That"} and response["multiplayerMode"] == "Solo"
    assert g["playerCount"] == 2 and not g["settings"]["aiPlayers"]
    assert scenario["id"] == "c01104" and scenario["difficulty"] == "Easy"
    return dict(gameId=g["id"], git=g["git"], scenario=scenario["id"], round=scenario["turn"],
                step=g["scenarioSteps"], phase=g["phase"], phaseStep=g["phaseStep"],
                turn=g["turnPlayerInvestigatorId"], investigators={
                    iid: dict(name=v["name"]["title"], seat=v["playerId"],
                              resources=dict(v["tokens"]).get("Resource", 0),
                              actions=v["remainingActions"], ended=v["endedTurn"],
                              actionsTaken=v["actionsTaken"])
                    for iid, v in g["investigators"].items()})


def setup_answer(question):
    q = question.get("question", question)
    if question.get("label") in ("$chooseLeadInvestigator", "$label.choosePlayerToTakeTurn"):
        return next(i for i, c in enumerate(q["choices"]) if c.get("investigatorId") == "c01001")
    if q["tag"] == "Read":
        choices = q["readChoices"]["contents"]
        assert len(choices) == 1 and choices[0]["label"] == "$continue"
        return 0
    for i, choice in enumerate(q["choices"]):
        if choice.get("label") == "$label.doneWithMulligan":
            return i
        if len(q["choices"]) == 1 and choice.get("target", {}).get("tag") == "LocationTarget":
            assert choice["messages"][0]["tag"] == "RevealLocation"
            return i
    raise ValueError(f"Unexpected setup question: {q['tag']}")


def run(args, out):
    token = read(args.repo / "frontend/harness/.state.json")["token"]
    def api(method, path, body=None):
        request = Request(args.url + "/api/v1/arkham/" + path, method=method,
                          headers={"Authorization": "Token " + token, "Content-Type": "application/json"},
                          data=json.dumps(body).encode() if body is not None else None)
        with urlopen(request, timeout=20) as response:
            data = response.read()
            return json.loads(data) if data else None

    def log(event, **values):
        print(json.dumps(dict(event=event, **values), ensure_ascii=False), file=out, flush=True)
        print(event, flush=True)

    seed = args.weakness_seed if args.weakness_seed is not None else secrets.randbits(63)
    fixtures = audit(args.repo, seed)
    decks = []
    existing_names = {deck["name"] for deck in api("GET", "decks")}
    for d, weakness, weakness_name in fixtures:
        name = f"T02 Core {seed} {d['investigator_name']}"
        if name in existing_names:
            name += " " + secrets.token_hex(4)
        deck = api("POST", "decks", dict(deckId=str(d["id"]), deckName=name, deckUrl=None, deckList=d))
        saved = api("GET", "decks/" + deck["id"])["list"]
        assert saved["investigator_code"].removeprefix("c") == d["investigator_code"]
        assert {k.removeprefix("c"): v for k, v in saved["slots"].items()} == d["slots"]
        decks.append(dict(id=deck["id"], name=name, investigator=d["investigator_code"], fixture=d["id"],
                          slots=d["slots"], weakness=weakness, weaknessName=weakness_name, xp=0))
    log("imported", weaknessSeed=str(seed), decks=decks)
    params = dict(campaignId=None, scenarioId="01104", playerCount=2, deckIds=[None, None],
                  multiplayerVariant="Solo", campaignName=f"T02 Core {seed}", difficulty="Easy",
                  includeTarotReadings=False, options=[])
    created = api("POST", "games", params)
    gid = created["id"]
    route = "games/" + gid
    def fetch():
        return api("GET", route)
    log("created", params=params, gameId=gid, git=created["git"], mode=list(created["mode"]),
        question=[q["tag"] for q in created["question"].values()])
    assert created["git"] == "6ca3a2d89856daaabf76fd78cf28e8a340ddd604"
    initial = fetch()
    assert gid == initial["game"]["id"] and initial["multiplayerMode"] == "Solo"
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.chromium)
        page = browser.new_page(viewport={"width": 1550, "height": 1000})
        page.goto(args.url, wait_until="domcontentloaded")
        page.evaluate("(t) => localStorage.setItem('arkham-token', t)", token)
        game_url = args.url + "/#/" + route
        page.goto(game_url, wait_until="domcontentloaded")
        page.reload(wait_until="domcontentloaded")
        for deck in decks:
            item = page.locator(".deck-item").filter(has=page.get_by_text(deck["name"], exact=True))
            item.locator(".deck-item-use").click()
            iid = "c" + deck["investigator"]
            for _ in range(50):
                if iid in fetch()["game"]["investigators"]:
                    break
                time.sleep(0.1)
            else:
                raise AssertionError(f"Deck selection did not register for {iid}")
            if deck is decks[0]:
                page.reload(wait_until="domcontentloaded")
        for _ in range(16):
            g = fetch()["game"]
            pid, question = next(iter(g["question"].items()))
            if question["tag"] == "PlayerWindowChooseOne":
                break
            choice = setup_answer(question)
            q = question.get("question", question)
            opts = q["readChoices"]["contents"] if q["tag"] == "Read" else q["choices"]
            log("setup", step=g["scenarioSteps"], seat=pid, prompt=question.get("label", q["tag"]),
                choice=choice, selected=opts[choice].get("label", opts[choice]["tag"]))
            api("PUT", route, dict(tag="Answer", contents=dict(
                choice=choice, playerId=pid, questionVersion=g["scenarioSteps"])))
        else:
            raise ValueError("Did not reach an investigator turn")
        s = g["mode"]["That"]
        assert s["turn"] == 1 and g["phaseStep"]["contents"] == "InvestigatorTakesActionStep"
        assert any(v["label"] == "study" and v["revealed"] for v in g["locations"].values())
        for deck in decks:
            cards = s["playerDecks"]["c" + deck["investigator"]]
            assert Counter(c["cardCode"].removeprefix("c") for c in cards) == deck["slots"]
        log("first investigation", state=snapshot(fetch()), inGameDecksMatch=True, location="study")
        # Fetch the current board after answering setup over the normal HTTP choice endpoint.
        page.reload(wait_until="domcontentloaded")
        pool = page.locator(".resource--can-take:visible")
        def take(iid, resources):
            before = snapshot(fetch())
            assert before["turn"] == iid and before["investigators"][iid]["resources"] == resources
            expect(pool).to_have_text(str(resources))
            pool.click()
            expect(pool).to_have_text(str(resources + 1))
            after = snapshot(fetch())
            old, new = before["investigators"][iid], after["investigators"][iid]
            assert (new["resources"], new["actions"]) == (resources + 1, old["actions"] - 1)
            assert new["actionsTaken"][-1] == ["Resource"]
            log("UI resource", investigator=iid, before=before, after=after)
            return after

        take("c01001", 5)
        page.get_by_role("button", name="End turn", exact=True).click()
        expect(pool).to_have_text("5")
        before_reload = take("c01002", 5)
        with page.expect_response(lambda r: r.request.method == "GET"
                                  and r.url == args.url + "/api/v1/arkham/" + route) as response:
            navigation = page.reload(wait_until="domcontentloaded")
        restored = snapshot(response.value.json())
        assert navigation.status == response.value.status == 200 and page.url == game_url
        assert before_reload == restored and restored["gameId"] == gid
        names = [v["name"] for v in restored["investigators"].values()]
        assert set(names) == {"Roland Banks", "Daisy Walker"}
        for name in names:
            expect(page.get_by_text(name, exact=True).first).to_be_visible()
        expect(pool).to_have_text("6")
        log("browser reload", url=page.url, navigation=navigation.status, gameGET=response.value.status,
            restored=restored, visibleNames=names, visibleActiveResources=6)
        take("c01002", 6)
        exported = api("GET", route + "/export")["campaignData"]
        log("complete", initialGameSeed=str(exported["currentData"]["gameInitialSeed"]),
            savedStep=exported["step"], browser="Chromium " + browser.version)
        browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--url", default="http://127.0.0.1:3011")
    parser.add_argument("--chromium", default="/usr/bin/chromium")
    parser.add_argument("--weakness-seed", type=int)
    args = parser.parse_args()
    with args.out.open("x") as output:
        run(args, output)
