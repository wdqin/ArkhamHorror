# 验证日志与阶段决策 | 史诗模式

这是轻量、持续追加的记录，不要求另写每日周报。2026-12-03 已核验 T01，2026-12-04 已核验 T02。任务清单见 [03_PHASE0_TASKS.md](03_PHASE0_TASKS.md)。

## 1. 当日记录（每次复制一份，尽量5行）

- 日期 / Day / 任务编号：
- Owner实际用时 / Agent实际执行时间（无法获取则填未知）：
- 产出与证据（commit、路径、命令、测试结果）：
- 阻塞、假设与未验证项：
- 下一任务 / 需要Owner决定：

## 2. 设计决定记录

| ID | 日期 | 决定 | 原因/影响 | 状态 |
|---|---|---|---|---|
| POC-D001 | 待确认 | 两名标准30张调查员、10轮×3张作为PoC参数 | 降低开发与试验成本 | 候选 |
| POC-D002 | 待确认 | 先只支持最小异变集合，不承诺全卡池 | 验证核心创意 | 候选 |
| POC-D003 | 待确认 | 轮抽重叠卡反馈暂不记录 | 避免模糊偏好信号 | 候选 |

已明确的长期设计以 DESIGN_BASELINE 为准；PoC候选参数不自动变成长期规则。只有Owner确认后更新本表及必要的基线条目。

## 3. 轮抽测试记录

| ID | 真实/合成 | 角色/种子 | 用时 | 两人XP/弱点 | 合法/可导入 | 关键选择或失败原因 |
|---|---|---|---|---|---|---|
| DRAFT-01 |  |  |  |  |  |  |
| DRAFT-02 |  |  |  |  |  |  |
| DRAFT-03 |  |  |  |  |  |  |

自动测试另记录：样本数、通过/失败数、约束覆盖、失败种子、引擎实际导入样本。不得用过滤掉的失败来计算通过率。

## 4. 真人试玩记录（每次调查一份）

- ID：BASE-01 / MUT-01 / 其他
- 真实或手动模拟；引擎版本、种子、难度、剧本、两位调查员、卡组ID/XP：
- 当局规则、印记、疲劳状态来源（真实历史/合成历史）：
- 轮抽耗时 / 调查耗时 / 是否完成及实际结局：
- 决策变化1、2（原本会做什么；实际为何选择不同）：
- 游戏内策略变化（若无，也记录）：
- 规则负担（1轻–5重）/ 轮抽趣味（1低–5高）/ 愿意再开一局（1–5）：
- 发现的bug、明显失衡、刷取行为或意外协同：
- 最想保留 / 最想删掉 / 最值得再验证的机制：

比较说明：尽量同剧本、角色、难度，但轮抽与随机种子会造成差异。两次试玩只作为探索证据，不归因于单一变量、不声称统计显著。

## 5. 决策门记录

### D3 · 技术
- 原版双控独立剧本、合法卡组导入、第一轮双方行动及刷新续玩均已通过，可进入 T03。见 [T02 验收证据](#t02-evidence)。
- 异变接入最小实验：未测
- 阻塞与备选：未测
- 结论：待确认（继续集成 / 降级设计验证 / 暂停）

### D6 · 原型
- 轮抽、XP、合法性及导入：未测
- 疲劳状态与复现：未测
- 结论：待确认

### D14 · 继续与否

| 假设 | 目标 | 实际证据 | 结论 |
|---|---|---|---|
| H1 轮抽 | ≥3次计时，中位数≤10分钟；≥100组合法性抽样；至少2组实际导入 | 未测 | 未定 |
| H2 趣味 | ≥2次选卡偏好变化、≥1次局内策略变化；Owner愿意再玩 | 未测 | 未定 |
| H3 工程 | 至少一个整局异变在真实引擎运行且原版回归 | 未测 | 未定 |
| H4 可持续 | Owner预算约14小时；记录Agent耗时和扩展成本 | 未测 | 未定 |

- 已交付 / 未交付：
- 主要局限（尤其样本、手工模拟和未验证环境）：
- 继续开发的最大风险及证据：
- 下一阶段最多4周的可验证目标及工作量区间（若Go）：
- 最终决定：Go / Pivot / Stop/Archive（待Owner填写）

不因已有设计投入或已花时间默认继续。若仅验证趣味未验证集成，必须标记技术假设仍开放。

<a id="t01-evidence"></a>
## 2026-12-03 · T01 已完成

- **定位。** 实际 origin 为 `https://github.com/wdqin/ArkhamHorror.git`。原版对照 `6ca3a2d89856daaabf76fd78cf28e8a340ddd604` 可在其上游 `halogenandtoast/ArkhamHorror` 查询。审查时开发分支为 `dev@b6dbd3ea7d72b218c17f1b5cdcc6b4af63e05a32`。以前的文档导入记录 `64598a6ec` 只有日志模板。本次新增的 [开发基线](T01_DEVELOPMENT_BASELINE.md) 包含依赖、启动命令、指南、仓库结构、资产权利、估算与阻塞。
- **原版源码记录。** `git reflog show HEAD --date=iso-strict` 显示 04:35 UTC 已检出 `6ca3a2d89`，下次分支变动在构建之后。Cloud 本机 `tmp/cloud-setup/install.sh` 记录安装及构建参数；`install-replay.log` 记录 npm 安装 429 个包、Vite 构建 10.63 秒；`backend-build.log` 记录 API 链接安装、完成 291 项；`backend-tests.log` 记录独立的 Hspec 运行，576 例、0 失败。这三份输出时间在 05:03–05:05 UTC，已直接引用。以上日志位于同一 `tmp/cloud-setup/` 目录，只保存在该 Cloud 实例。
- **本机运行。** Compose 容器 `arkham-dev-db-1` 为 healthy，容器内执行 `postgres --version` 得 14.6。通过 3000 端口对 `/`、`/health`、`/api/v1/site-settings` 逐一 GET，均为 200；设置响应实际解析为含 `assetHost` 的 JSON 对象。Chromium 登录页、登录请求和对局刷新均为 200。复用原版 dist 与 API；此次未执行 README 的 Docker 快速安装或源码 watch 流程。
- **公网证据范围。** 已有 Chromium 历史数据库仅按域名和已知游戏路由只读核对，记录试玩域名首页 6 次、同一对局路由 3 次访问。访问次数不能证明每次登录或渲染成功；上述状态码、设置解析和刷新断言均为 Cloud 本机实测。本次无新增公网验收。
- **开发分支。** `/workspace/work/dev-merge-tc.log`、`dev-merge-tests.log`、`dev-merge-vite.log` 对应开发前端类型检查、3/3 测试及 16.05 秒的 Vite 构建；产物在独立目录。合并时末次类型检查与 3 项测试通过。`/workspace/work/dev-merge-backend.log` 最后一项为 686/6644，构建被中止；`dev-merge-runner.log` 记录单模块检查时 GHC 接口 unit ID 不匹配。保留该限制，未将原版 576 项结果计入 dev。
- **依据与用时。** T01 的固定提交、可复现启动方案、指南核查、估算和阻塞列表均已交付。固定版没有 Homebrew 指南，已阅读并固定后续上游文档版本。原版源码与浏览器两条路径均有实证。Owner / Agent 实际总用时未计，Owner 预计可在 5–10 分钟内复核。下一任务为 T02。

<a id="t02-progress"></a>
## 2026-12-03 · T02 部分完成

- 既有 `/workspace/work/arkham-acceptance/game_check.py` 使用仓库中的 `frontend/harness/fixtures/decks/20344.json`（Roland Banks）和 `101.json`（Daisy Walker），通过卡组 API 导入。其建局参数为 `campaignId=01`、`scenarioId=null`、`playerCount=2`、`multiplayerVariant=Solo`。已有 ID 文件为同目录 `acceptance-game-id`。
- 本次仅登录已有测试账号并读取记录。首次查询使用了与该客户端不符的认证格式，游戏和卡组 GET 返回 401；按项目客户端实现重查，两项均为 200。卡组列表含两份 Playtest 卡组，已有对局 `ef410f52-7f73-4bd9-9008-7476a8329e02` 返回 Solo、Roland Banks、Daisy Walker、待处理提示 `ContinueCampaign`。
- 本机 Chromium 登录后打开这局，从页面运行状态读取 ID、两位调查员与提示，刷新并断言三项相同，通过。没有推进游戏。尚缺 Chapter 1 **独立剧本**中对两副牌合法性的验收和进入正式回合、实际操控两人的记录，T02 保留未勾选。

<a id="t02-evidence"></a>
## 2026-12-04 · T02 已完成

**验收局** `17d9d80a-93dc-4d3d-9e3f-538b04526875`。选用初版核心盒《狂热者之夜》第一幕 *The Gathering*（群集），Easy。API 建局参数含 `campaignId=null`、`scenarioId="01104"`、`multiplayerVariant="Solo"`、`playerCount=2`、`deckIds=[null,null]`、`includeTarotReadings=false`、`options=[]`。两个空位用于随后在页面选牌。返回的 `mode` 只有剧本分支 `That`，剧本 ID 为 `c01104`，起始提示为 `PickScenarioSettings`。同一 harness 账号控制两个座位，`aiPlayers={}`。完整请求、两个卡组 ID、逐动作快照与浏览器断言见 [运行日志](evidence/t02/core-run.jsonl)。

**运行版本**由 API 返回的 `game.git` 和原版 checkout 的 HEAD 双重核对，均为 `6ca3a2d89856daaabf76fd78cf28e8a340ddd604`。复用 T01 的 PostgreSQL、已构建 API 和前端 dist，Chromium 156.0.8078.79。交接文档单独检出于 `3550eb7d95c2ae9f9735ba307c72f9d9b52c86ca`。检查时远端 dev 同 SHA，旧日志止于战役的 ContinueCampaign。验收局的引擎初始种子为 `-7813191986791516302`，读取自正常存档导出；建局 API 自行生成此种子。

### 两副 0 XP 卡组

| 调查员 / fixture | 常规构筑范围 | 必须加入的签名牌及专属弱点 | 本局随机基础弱点 |
|---|---|---|---|
| Roland Banks · 20344 | 守护者、中立 0–5，探求者 0–2 | Roland’s .38 Special（01006）、Cover Up（01007）各 1 | Mob Enforcer（01101） |
| Daisy Walker · 101 | 探求者、中立 0–5，潜修者 0–2 | Daisy’s Tote Bag（01008）、The Necronomicon（01009）各 1 | Stubborn Detective（01103） |

- 以固定版 `frontend/public/cards_en.json` 的角色背面条件、卡牌职业、等级、牌名及 `deck_limit` 逐项核验。两副各有 30 张常规牌，均为初版核心盒 0 级牌，同一调查员内按英文牌名合并计数，每名至多 2 张且满足卡面上限。角色要求的两张签名牌和一张随机基础弱点各计 1 张，分别合计 33 张。按原版无禁限表构筑。归档第一行的 `decks[].slots` 是最终逐卡号、张数和两次导入的 ID。[核验代码](evidence/t02/decks.py) · [最终卡表](evidence/t02/core-run.jsonl)
- 使用两份 fixture 的副本。Roland 的 `01000` 是随机弱点占位，Daisy 的 `01102` 是预选弱点。为让总控可在同一 Chapter 1 卡池复现，将初版核心盒的 8 种真实基础弱点按实体张数展开为 10 张，用 Python `Random.sample` 无放回分给两人，种子 `6670615906136036147`。只替换两副牌的基础弱点槽。导入后分别 GET 回读并比对全部牌数，进入剧本后再次按卡号对照实际 `mode.That.playerDecks`。后端导入接口仅检查卡号已有实现。
- 独立模式每位调查员单独计算 XP。0–9、10–19、20–29、30–39、40–49 XP 依次追加 0、1、2、3、4 张随机基础弱点，最高 49 XP。本局每人 0 XP，额外弱点均为 0，角色要求的随机基础弱点仍各 1 张。[规则参考 · Standalone Mode](https://arkhamdb.com/rules#Standalone_Mode)

### 实际操作与恢复

用游戏页面选择两副已导入的卡组，按引擎给出的普通选项选 Roland 领队、继续导言、两人保留起手牌、确认设置、揭示书房并放置两人，再选 Roland 先行动。设置中的回答通过与客户端相同的普通 `Answer` 提交，仅选择当前题目提供的选项。行动和刷新由 Playwright 操作真实页面。第 1 轮处于 `InvestigationPhase / InvestigatorTakesActionStep`，两人在书房，Roland 先手。

| 剧本步骤 | 页面操作 | 实际资源 / 常规剩余行动 |
|---|---|---|
| 8 → 9 | Roland 点击可用的资源标记 | Roland 5 / 3 → 6 / 2，Daisy 仍为 5 / 3 |
| 9 → 10 → 11 | Roland 点击 End turn，换 Daisy 点击资源 | Roland 结束回合并保有 6 资源；Daisy 5 / 3 → 6 / 2 |
| 11 → 11 | 刷新同一游戏路由 | 页面及重新发出的游戏 GET 均为 200。对局 ID、两人 ID 和座位、轮次、当前行动者、资源、剩余行动、结束标记和行动记录均与刷新前一致。页面可见两人姓名及 Daisy 的 6 资源 |
| 11 → 12 | 刷新后 Daisy 再点资源 | Daisy 6 / 2 → 7 / 1，行动记录为两次 Resource。Roland 仍为 6 资源，已结束回合 |

**复查与重跑。** 在文档工作树根目录运行第一条命令，可离线查看原始证据。其余命令用于重跑，会新建对局及两副卡组。先按 [T01 启动说明](T01_DEVELOPMENT_BASELINE.md) 确认数据库与 API 可用。本机已有 5433 数据库，单独启动 `bash tmp/cloud-setup/start-api.sh`（原版根目录，3002）；在原版 `frontend/` 运行 `./node_modules/.bin/vite preview --host 127.0.0.1 --port 3011 --strictPort`。脚本需要 Python Playwright 和本机 Chromium。弱点种子可复现卡表，正常新开的游戏会有自己的游戏 ID 和洗牌结果。

```sh
jq -c 'select(.event=="browser reload" or .event=="complete")' docs/epic-mode/evidence/t02/core-run.jsonl
game_checkout=/workspace/ArkhamHorror
(cd "$game_checkout/frontend" && HARNESS_API_BASE=http://127.0.0.1:3002/api/v1 node harness/cli.mjs login >/dev/null)
python3 docs/epic-mode/evidence/t02/smoke.py --repo "$game_checkout" \
  --weakness-seed 6670615906136036147 --out "$(mktemp -d)/t02.jsonl"
```

**探索过程与边界。** 当前实例没有上次的外部 `game_check.py`，使用仓库自带的 harness 认证和 fixture。首次核对导入回读时，服务端卡号带序列化前缀 `c`，逐字比较失败；归一该前缀后逐项比对通过。探索局 `7a3849db-78c5-4832-825a-79cc8127db00` 也完成了双控、刷新与续玩，但引擎从默认全池抽得 Dread Curse（07039）和 2026 核心盒的 Pursued（12102），因此另开上述初版核心盒验收局。旧战役 `ef410f52-7f73-4bd9-9008-7476a8329e02` 没有收到本次操作。验收止于首个调查回合的刷新续玩，证明范围为该运行实例；数据库重启恢复和剧本结局未测。下一任务是 T03 隔离异变实验，D3 技术门仍待该实验。Owner / Agent 实际总用时未计，预计 5 分钟可复核日志。

**脚本复跑。** 相同弱点种子再次导入相同卡表。首次复跑在 Roland 选牌后因脚本等待卡组行消失而超时，服务端已登记 Roland。改为等服务端登记角色后，重新建局 `0989da9f-3398-4ca9-b3fe-5afe7b3a3693` 完整跑通：两人各取资源、刷新相等、Daisy 续行动均通过，输出末行为 `complete`。
