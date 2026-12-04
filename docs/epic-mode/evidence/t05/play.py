"""Drive the actual draft page interactively, or replay recorded pack keys in a fresh browser."""
import argparse
import json
from itertools import chain
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

HERE = Path(__file__).resolve().parent
DATA = HERE.parent.parent / "data/t04/pool.json"
IDS = ["01001", "01002"]


def play(args):
    pools = json.loads(DATA.read_text())["investigators"]
    replay = json.loads(args.replay.read_text())["picks"] if args.replay else None
    if replay is not None and len(replay) != 20:
        raise ValueError("Expected 20 recorded picks")
    args.out.mkdir(parents=True, exist_ok=False)
    xp = dict.fromkeys(IDS, 0)
    picks = {iid: [] for iid in IDS}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.chromium)
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        page.goto(args.url)
        page.get_by_role("button", name="开始选牌", exact=True).click()
        for index in range(20):
            iid, rnd = IDS[index % 2], index // 2 + 1
            p = pools[iid]
            expect(page.locator("#heading")).to_have_text(p["name"])
            expect(page.locator("#round")).to_have_text(f"第 {rnd} / 10 轮")
            keys = p["round_offers"][rnd-1]
            options = page.locator(".pack")
            expect(options).to_have_count(3)
            print(f"{rnd}/10 {p['name']}  |  {xp[iid]} XP", flush=True)
            for i, key in enumerate(keys):
                pack, opt = p["packs"][key], options.nth(i)
                expect(opt).to_have_attribute("data-pack", key)
                expect(opt.locator(".kicker")).to_contain_text(f"整包 {pack['xp']} XP")
                new = xp[iid] + pack["xp"]
                for j, code in enumerate(pack["cards"]):
                    card, row = p["cards"][code], opt.locator(".card").nth(j)
                    expect(row).to_contain_text(card["name"])
                    expect(row).to_contain_text(f"Lv.{card['level']} · {code}")
                expect(opt.locator(".preview")).to_contain_text(f"{xp[iid]} → {new} XP")
                expect(opt.locator(".preview")).to_contain_text(f"额外弱点 {xp[iid]//10} → {new//10} 张")
                print(f"  {'ABC'[i]}  {pack['name']} +{pack['xp']} XP  "
                      + " / ".join(p['cards'][c]['name'] for c in pack['cards']), flush=True)
            if replay is None:
                choice = input("A/B/C > ").strip().upper()
                while choice not in ("A", "B", "C"):
                    choice = input("A/B/C > ").strip().upper()
                pos = "ABC".index(choice)
            else:
                pos = keys.index(replay[index]["pack"])
            options.nth(pos).click()
            expect(page.locator("#heading")).to_have_text(p["name"])
            page.get_by_role("button", name="确认选包", exact=True).click()
            picks[iid].append(keys[pos])
            xp[iid] += p["packs"][keys[pos]]["xp"]
            for code in IDS:
                n = len(picks[code]) * 3
                expect(page.locator(f'.meter[data-iid="{code}"] span')).to_have_text(
                    f"{n}/30 张 · {xp[code]} XP · 额外弱点 {xp[code]//10} 张")
        if replay is None:
            input("两副 30 张主牌已选满，按回车确认两副牌表 > ")
        page.get_by_role("button", name="确认两副牌表", exact=True).click()
        expect(page.locator("#heading")).to_have_text("牌表已确认")
        for label, file in [(f"导出 {pools[i]['name']}", i + ".json") for i in IDS] + [("下载选择记录","draft.json")]:
            with page.expect_download() as download:
                page.get_by_role("button", name=label, exact=True).click()
            download.value.save_as(args.out / file)
        record = json.loads((args.out / "draft.json").read_text())
        for iid in IDS:
            cards = list(chain.from_iterable(pools[iid]["packs"][k]["cards"] for k in picks[iid]))
            assert len(cards) == 30 and record["mainDecks"][iid] == {c:cards.count(c) for c in cards}
        print("PASS 20 confirmations, 60 option previews, 40 post-pick meters; elapsedMs =", record["elapsedMs"])
        print("browser", browser.version)
        browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:3000")
    parser.add_argument("--chromium", default="/usr/bin/chromium")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--replay", type=Path)
    play(parser.parse_args())
