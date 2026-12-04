const $ = (id) => document.getElementById(id);
const ids = ["01001", "01002"];
const storageKey = "epic-t05-2991686e7-v1";
const now = () => Math.round(performance.timeOrigin + performance.now());
let pools, rules, weaknesses, session;
let selected = null;

function node(tag, text, cls) {
  const e = document.createElement(tag);
  if (text !== undefined) e.textContent = text;
  if (cls) e.className = cls;
  return e;
}
function button(label, handler) {
  const b = node("button", label);
  b.type = "button";
  b.onclick = handler;
  return b;
}
function save(next) {
  sessionStorage.setItem(storageKey, JSON.stringify(next));
  session = next;
}
function requireThat(ok, message) {
  if (!ok) throw new Error(message);
}
const extra = (xp) => Math.floor(xp / rules.extra_basic_weakness_per_xp);

function evaluate(iid, keys) {
  const pool = pools[iid],
    slots = {},
    titles = {};
  let xp = 0,
    size = 0;
  for (const [i, key] of keys.entries()) {
    requireThat(pool.round_offers[i]?.includes(key), "所选包不在本轮菜单中");
    const pack = pool.packs[key];
    requireThat(pack.cards.length === rules.cards_per_pick, "包内张数不符");
    let cost = 0;
    for (const code of pack.cards) {
      const c = pool.cards[code];
      requireThat(
        c.deckbuilding_access.some(
          (f) => c.factions.includes(f) && c.level <= pool.allowed_factions_max_level[f],
        ),
        "职业或等级不符：" + code,
      );
      slots[code] = (slots[code] || 0) + 1;
      titles[c.name] = (titles[c.name] || 0) + 1;
      requireThat(titles[c.name] <= c.title_limit, "超过同名上限：" + c.name);
      cost += c.xp;
      size++;
    }
    requireThat(pack.xp === cost, "包 XP 与逐卡合计不符");
    xp += cost;
  }
  requireThat(xp <= rules.max_xp && size <= rules.deck_size, "超过独立模式构筑上限");
  return { slots, size, xp, extra: extra(xp) };
}
function keysFor(iid) {
  return session.picks.filter((p) => p.investigator === iid).map((p) => p.pack);
}
function showMeters(states, active) {
  $("meters").replaceChildren(
    ...ids.map((iid) => {
      const s = states[iid],
        box = node("div", undefined, "meter" + (iid === active ? " active" : ""));
      box.dataset.iid = iid;
      box.append(
        node("b", pools[iid].name),
        node("span", s.size + "/30 张 · " + s.xp + " XP · 额外弱点 " + s.extra + " 张"),
      );
      return box;
    }),
  );
}
function showDecks(states, review) {
  $("decks").replaceChildren(
    ...ids.map((iid) => {
      const d = node("details");
      d.open = review;
      const s = states[iid],
        p = pools[iid];
      d.append(node("summary", p.name + " · 已选 " + s.size + " 张"));
      for (const [code, n] of Object.entries(s.slots).sort()) {
        const c = p.cards[code],
          row = node("div", undefined, "deckline");
        row.append(node("span", c.name + " ×" + n), node("small", "Lv." + c.level + " · " + code));
        d.append(row);
      }
      if (!s.size) d.append(node("p", "尚未选择卡包。"));
      if (review) {
        const r = p.required_outside_30;
        d.append(
          node(
            "p",
            "另加专属牌 " +
              r.signature +
              "、专属弱点 " +
              r.signature_weakness +
              "、随机基础弱点 " +
              (r.random_basic_weakness_base + s.extra) +
              " 张。",
            "extra",
          ),
        );
        if (session.finishedAt)
          d.append(
            node("p", session.draws[iid].map((c) => weaknesses[c].name + " " + c).join(" / "), "extra"),
          );
      }
      return d;
    }),
  );
}
function download(name, data) {
  const url = URL.createObjectURL(
    new Blob([JSON.stringify(data, null, 2) + "\n"], { type: "application/json" }),
  );
  const a = node("a");
  a.href = url;
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 30000);
}
function exportDeck(iid, state) {
  const r = pools[iid].required_outside_30;
  const slots = { ...state.slots, [r.signature]: 1, [r.signature_weakness]: 1 };
  for (const code of session.draws[iid]) slots[code] = (slots[code] || 0) + 1;
  return {
    name: "T05 " + pools[iid].name,
    investigator_code: iid,
    investigator_name: pools[iid].name,
    slots,
    xp: state.xp,
    sideSlots: {},
    taboo_id: null,
  };
}
function finish(states) {
  const bag = Object.entries(weaknesses).flatMap(([code, card]) => Array(card.quantity).fill(code));
  const draws = {};
  for (const iid of ids) {
    requireThat(states[iid].size === rules.deck_size, "须先选满 30 张主牌");
    draws[iid] = [];
    const count = pools[iid].required_outside_30.random_basic_weakness_base + states[iid].extra;
    for (let n = 0; n < count; n++) {
      requireThat(bag.length > 0, "基础弱点池不足");
      const index = Math.floor(Math.random() * bag.length);
      draws[iid].push(bag.splice(index, 1)[0]);
    }
  }
  save({ ...session, draws, finishedAt: now() });
  render();
}
function render() {
  const count = session.picks.length,
    round = Math.floor(count / 2) + 1;
  const review = count === rules.rounds * 2;
  const active = review ? null : ids[count % 2];
  const states = Object.fromEntries(ids.map((id) => [id, evaluate(id, keysFor(id))]));
  $("intro").hidden = true;
  $("play").hidden = false;
  $("round").textContent = review ? "两副牌组" : "第 " + round + " / " + rules.rounds + " 轮";
  $("heading").textContent = review
    ? session.finishedAt
      ? "牌表已确认"
      : "确认两副牌表"
    : pools[active].name;
  $("progress").textContent = session.finishedAt
    ? "选牌用时 " + ((session.finishedAt - session.startedAt) / 1000).toFixed(1) + " 秒"
    : count + " / 20 次选择";
  showMeters(states, active);
  showDecks(states, review);
  const options = $("options"),
    actions = $("actions");
  options.replaceChildren();
  actions.replaceChildren();
  if (review) {
    if (!session.finishedAt) actions.append(button("确认两副牌表", () => finish(states)));
    else {
      for (const iid of ids)
        actions.append(
          button("导出 " + pools[iid].name, () => download(iid + ".json", exportDeck(iid, states[iid]))),
        );
      actions.append(
        button("下载选择记录", () =>
          download("draft.json", {
            ...session,
            elapsedMs: session.finishedAt - session.startedAt,
            mainDecks: Object.fromEntries(ids.map((id) => [id, states[id].slots])),
          }),
        ),
      );
      actions.append(
        button("开始新轮抽", () => {
          sessionStorage.removeItem(storageKey);
          location.reload();
        }),
      );
    }
    return;
  }
  const p = pools[active],
    before = states[active];
  const confirm = button("确认选包", () => {
    if (selected === null || count !== session.picks.length) return;
    const next = evaluate(active, [...keysFor(active), selected]);
    const entry = {
      round,
      investigator: active,
      pack: selected,
      option: "ABC"[p.round_offers[round - 1].indexOf(selected)],
      xp: [before.xp, next.xp],
      extra: [before.extra, next.extra],
      elapsedMs: now() - session.startedAt,
    };
    save({ ...session, picks: [...session.picks, entry] });
    selected = null;
    render();
    window.scrollTo(0, 0);
  });
  confirm.disabled = true;
  actions.append(confirm);
  p.round_offers[round - 1].forEach((key, idx) => {
    const pack = p.packs[key],
      after = evaluate(active, [...keysFor(active), key]);
    const b = button("", () => {
      selected = key;
      for (const item of options.children) item.setAttribute("aria-pressed", String(item === b));
      confirm.disabled = false;
    });
    b.className = "pack";
    b.dataset.pack = key;
    b.setAttribute("aria-pressed", "false");
    const kicker = node("div", undefined, "kicker");
    kicker.append(node("span", "选项 " + "ABC"[idx]), node("span", "整包 " + pack.xp + " XP"));
    b.append(kicker, node("h2", pack.name), node("p", pack.synergy, "synergy"));
    for (const code of pack.cards) {
      const c = p.cards[code],
        row = node("div", undefined, "card");
      row.append(node("strong", c.name), node("small", "Lv." + c.level + " · " + code + " · " + c.role));
      b.append(row);
    }
    const meter = node("div", undefined, "preview");
    meter.append(
      node("span", before.xp + " → " + after.xp + " XP"),
      node(
        "span",
        "额外弱点 " + before.extra + " → " + after.extra + " 张",
        after.extra > before.extra ? "warn" : "",
      ),
    );
    b.append(meter);
    options.append(b);
  });
}
async function readJson(path) {
  const response = await fetch(path);
  if (!response.ok) throw new Error("无法读取 " + path);
  return response.json();
}
try {
  const [pool, weaknessPool] = await Promise.all([readJson("/pool.json"), readJson("/weaknesses.json")]);
  pools = pool.investigators;
  rules = pool.rules;
  weaknesses = weaknessPool;
  const saved = sessionStorage.getItem(storageKey);
  if (saved) {
    session = JSON.parse(saved);
    render();
  } else $("intro").hidden = false;
  $("notice").hidden = true;
  $("start").onclick = () => {
    save({ baseline: "2991686e716efcaddf0ee87d8b0bd1d4c501e22b", picks: [], startedAt: now() });
    render();
    // Start the interval at the first render of the three options, before user input.
    save({ ...session, startedAt: now() });
  };
} catch (error) {
  $("notice").hidden = false;
  $("notice").textContent = error.message;
  $("notice").className = "error";
}
