# 验证日志与阶段决策 | 史诗模式

这是轻量、持续追加的记录，不要求另写每日周报。2026-12-03 已核验 T01，2026-12-04 已核验 T02、T03、T04 和 T05。任务清单见 [03_PHASE0_TASKS.md](03_PHASE0_TASKS.md)。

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
| DRAFT-01 | Agent 逐次操作页面 | Roland、Daisy / T04 固定菜单 | 83.519 秒 | 18 XP / 额外 1；21 XP / 额外 2 | 30+30 张主牌，同局导入通过 | 两次指定阈值均复现，[逐选记录](evidence/t05/run/draft.json) |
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

<a id="d3-summary"></a>
### D3 · 技术验收与总控交接

**T03 已通过，可进入 T04。** T02 已验收独立建局、两副合法卡组、双控行动和刷新续玩。[T02 验收记录](#t02-evidence)

T03 在《The Gathering》的内存引擎测试中复制了同一起始局面。Roland Banks 持有 5 资源、3 次行动，在三组中都打出同一张 Emergency Cache（01088）。默认关闭时资源升至 8，开启时升至 9，开启后再关闭则升至 8。三组均剩 2 次行动，同一张牌均进入弃牌堆。两项聚焦测试和全部 581 项后端测试均通过。[实测输出](evidence/t03/engine-test.txt)

这说明剧本可以按局启用资源修正器，关闭后恢复卡牌的原版结算。额外的 1 资源是验证开关的临时数值；正式异变的数值、前端展示及整局体验留待后续验收。下一任务是为 Roland 和 Daisy 准备合法候选卡池。[T03 接入位置与复现命令](#t03-evidence) · [任务清单](03_PHASE0_TASKS.md)

### D6 · 原型
- T05 已验证固定菜单、双人 XP、两副牌同局实机导入。[记录](#t05-evidence)
- 疲劳状态与复现：未测
- 结论：待确认

### D14 · 继续与否

| 假设 | 目标 | 实际证据 | 结论 |
|---|---|---|---|
| H1 轮抽 | ≥3次计时，中位数≤10分钟；≥100组合法性抽样；至少2组实际导入 | T05 一组双人牌表实机导入，Agent 一次交互计时；真人计时及其余样本待测 | 未定 |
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

<a id="t03-evidence"></a>
## 2026-12-04 · T03 已完成 · D3 技术门通过

**结论。** 在原版结算链上，《The Gathering》的独立剧本实例可以按开关提供额外资源。Roland 打出同一张 Emergency Cache（01088），默认获得 3 资源，开启后获得 4，显式关闭后又获得 3。游戏事件、牌张和起始状态均相同。实验取值 +1 只用于区分结算结果。实现与测试提交为 `acd0edd75d6dfbd8fde0a561d241a938a99ea41b`，父提交为 T02 交付 `45b5134997c70b25c25cc37c352178eacbfb38aa`。

| 剧本收到的开关操作 | 起始资源 / 行动 | 打出事件后的预期资源 | 实际资源 / 行动 | 牌的去向 |
|---|---|---:|---|---|
| 默认关闭，无选项 | 5 / 3 | 8 | 8 / 2 | 同一实体牌进入弃牌堆 |
| 开启 `epic-t03-resources` | 5 / 3 | 9 | 9 / 2 | 同上 |
| 开启，再送入 `epic-t03-off` | 5 / 3 | 8 | 8 / 2 | 同上 |

**实验方法。** 仓库原有 Emergency Cache 的 +3 回归测试和 `AdditionalResources` 修正器。在现有原版回归旁新增一项 Hspec 对照。先生成一张有归属的牌并放入 Roland 手牌，用 `withRewind / cloneTestApp` 为三组复制同一局面、消息队列和引擎随机状态。每组只改变 `HandleOption (CampaignVariant …)` 的输入，然后调用同一个 `playCard`，由引擎处理出牌、消耗行动、获得资源和弃置。断言比较实际资源、剩余行动及弃牌的实体 ID；没有向任何试玩存档发请求。[对照测试](../../backend/arkham-api/tests/Arkham/Event/Events/EmergencyCacheSpec.hs) · [测试驱动](../../backend/arkham-api/tests/TestImport/New.hs)

**代码接入位置。**

- **模式标识。** 建局接口已有 `options → HandleOption` 的消息路径。本次只在独立《The Gathering》的处理器识别实验用 `CampaignVariant`，将布尔值写入本局 `scenarioMeta.epicT03Resources`。缺少此键时读作关闭。仓库已有的 Epic Multiplayer 是跨组联动功能，本实验使用独立的标识。[剧本开关与修正器](../../backend/arkham-api/library/Arkham/Scenario/Scenarios/TheGathering.hs) · [建局入口](../../backend/arkham-api/library/Api/Handler/Arkham/Games.hs)
- **定义、实体与结算。** Core 卡定义 `emergencyCache` 为中立、费用 0，实体牌的 `pcId` 区分同版不同张。事件脚本仍是 `onPlay $ gainResources you 3`。开关开启时剧本的 `HasModifiersFor` 通过 `everyoneGets` 提供 `AdditionalResources 1`。调查员处理 `Do (TakeResources …)` 时汇总修正，按修正后的数值发出 `GainsResources` 窗口并放置资源。本次是调查员层面的剧本修正，其作用范围包括走这条结算路径的其他资源获取；T03 的实测触发仅取 Emergency Cache。[卡定义](../../backend/arkham-api/library/Arkham/Event/Cards/NightOfTheZealot.hs) · [实体牌](../../backend/arkham-api/library/Arkham/Card/PlayerCard.hs) · [事件脚本](../../backend/arkham-api/library/Arkham/Event/Events/EmergencyCache.hs) · [资源结算](../../backend/arkham-api/library/Arkham/Investigator/Runner.hs)
- **存档与展示。** 现有独立剧本重建路径会传递场景 meta；导出结构为 `campaignData.currentData.gameMode.That.meta`。前端解码该 meta，卡牌详情仍读取卡库中的印刷规则文本。本次只实测引擎结算，数据库重启恢复、浏览器开关及动态规则文字均未验收。[剧本重建](../../backend/arkham-api/library/Arkham/Game/Runner.hs) · [存档导出](../../backend/arkham-api/library/Api/Arkham/Export.hs) · [前端剧本解码](../../frontend/src/arkham/types/Scenario.ts) · [卡牌详情](../../frontend/src/arkham/components/CardOverlay.vue)

**复现命令。** 在交付提交的仓库根目录执行以下命令，本机工具链与依赖见 T01。第一行用于此 Cloud 实例。测试只在内存中创建局面，可直接复跑。

```sh
source /workspace/ArkhamHorror/tmp/cloud-setup/activate.sh
cd backend
stack --lock-file error-on-write --no-terminal --jobs 4 test --fast \
  --ghc-options '-DDEVELOPMENT -j4' arkham-api:test:spec \
  --test-arguments='--match "Emergency Cache" --seed 303 +RTS -N4 -RTS'
```

**实测输出。** 交付分支聚焦运行 `2 examples, 0 failures`，引擎初始种子 `571520528507581043`，实体牌 `d313a0c2-c7b6-4e60-b48a-a5d3a0053188`。对照三组依次输出 `resources=5->8`、`5->9`、`5->8`，均为 `actions=3->2`。另在 `backend/arkham-api/` 运行本次构建的完整 `.stack-work/dist/x86_64-linux/ghc-9.12.2/build/spec/spec --seed 303 +RTS -N4 -RTS`，结果 `581 examples, 0 failures`。Hspec 的 303 用于测试运行；引擎初始种子和牌 UUID 随运行生成，三臂在同一次运行中共享它们。[原始输出节选](evidence/t03/engine-test.txt)

**范围与限制。** 初次复用编译缓存时缺少 HIE 文件，主动中断该次构建，补齐同版缓存后，交付分支的库和测试正常构建。聚焦测试耗时 0.1764 秒，全套 Hspec 16.8438 秒，均不含编译。T02 的独立建局、两副合法卡组、双控行动和刷新续玩已从原日志复核，本次没有重开 T02。实验没有改数据库、原试玩存档或前端。D3 工程结论为继续集成，可进入 T04；未来接入选定的整局异变时可复用“局内标识 → 修正器 → 原版结算 → 关闭对照”这条路径。Owner / Agent 总用时未计，已有缓存时预计 5 分钟可复核。

<a id="t04-evidence"></a>
## 2026-12-04 · D4 / T04 候选池与三张卡包 · 通过

**交付给 T05。** 读取 `docs/epic-mode/data/t04/pool.json`。版本 1 数据包含经典 Roland 和 Daisy 的候选版本、每组三张的协同理由、包 XP 与十轮菜单。每张普通牌都有原名、印次 ID、卡包、等级/XP、功能、分区、构筑入口、同名上限与出处。卡库基线为 `834d2bdf9feafc1df0fa81fcbede3e6f5482772c`。固定核心及实验区按手工样本划分，独立附上公开牌表样本的入表次数。[数据与读取示例](data/t04/README.md) · [候选池](data/t04/pool.json)

| 经典调查员 | 固定核心 + 实验版本 | 三张包 | 穷举的十轮路径 | 中途无合法选项 | 全部终局 |
|---|---:|---:|---:|---:|---|
| Roland Banks · 01001 | 12 + 33 | 15 | 59,049 | 0 | 均为 30 张，0–40 XP |
| Daisy Walker · 01002 | 11 + 37 | 16 | 59,049 | 0 | 均为 30 张，0–38 XP |

逐卡对照固定卡库，检查职业/等级、特殊准入、同名跨级别的合计上限、签名和基础弱点要求。对每位调查员，从空主牌起遍历固定菜单的所有分支，每个可到达的选牌点均有三个合法包，各占一个 XP 档。所有终局均低于独立模式的 49 XP 上限。签名与弱点在 30 张主牌外处理。后台 `Arkham.PlayerCard.allPlayerCards` 查到全部 86 个不同版号（两池共享 7 个）。本次使用只读卡库与注册表，没有创建对局或写入试玩存档。[离线校验器](data/t04/validate.py) · [实测输出](evidence/t04/validation.txt)

**社区样本。** 2025-10-01 至 10-14 的 ArkhamDB 公共日期接口共返回 143 条发布记录；筛选后 Roland 6 副、Daisy 8 副。按精确印次计，Roland 的 Machete（01020）出现在 2/6 副，Daisy 的 Perception（01090）出现在 5/8 副、Shortcut（02022）出现在 6/8 副。可按日期与牌表 ID 检查匹配结果。样本小、未按作者去重，不能据此确定全社区按功能 Top-K。[样本与牌表编号](data/t04/published-sample.json) · [取样口径](data/t04/README.md#来源和证据)

**手工盲选，1 位 Game Director，2 次选择。** 选择、XP、弱点变化与理由取自 Owner 的反馈。原记录没有六包的逐卡编号；下表按已知局面重建，括号为整包 XP。对应版号、协同说明在数据文件中，能到达两个局面的前序选包在反馈文件中。[反馈与重建路径](data/t04/feedback.json)

| 局面 | A | B（实际选择的位置） | C |
|---|---|---|---|
| Roland 第 6/10 轮，7 XP | .45 Automatic、Prepared for the Worst、Overpower（0） | Medical Student、First Aid (3)、Inspiring Presence（3） | Magnifying Glass (1)、Deduction、Working a Hunch（1） |
| Daisy 第 7/10 轮，11 XP | Ward of Protection (2)、Deny Existence、Logical Reasoning（2） | Old Book of Lore (3)、Research Librarian、Astounding Revelation（3） | Fingerprint Kit、Deduction、Crack the Case（0） |

- **Roland 选 B，7 → 10 XP，额外基础弱点 0 → 1。** 两把普通武器加上专属枪已能应敌，之后还能补牌。A 仍有竞争力，这次空盟友位和回复更重要。重建的 B 用医学生进场治疗并承伤，配合升级急救和能治疗、重整盟友的技能。
- **Daisy 选 B，11 → 14 XP，额外基础弱点维持 1。** A 的应急和 C 的取证提速都有吸引力。Owner 表示《Old Book of Lore》未满两张时基本必拿。重建的 B 用馆员找书兼承伤，古卷和馆员的搜索都能触发惊人发现；古卷的秘能可帮助打出找到的牌。
- 六包均被认为对角色有意义，两轮都没有整轮拒选。反馈只说明上述局面中的取舍，战斗、取证和防御方向均保留。后续可固定 Daisy 的三包，只变已选古卷数量或版本。若已有两张，B 会超限，复测应记录为不可选；比较偏好时可用零张与一张、或一张不同版本的合法局面。

**复核。** 从仓库根目录运行第一条命令即可复现两次反馈的数值与全路径结果。第二段为可选的引擎注册表核对，使用 T01/T03 已编译的 Stack 环境。

```sh
python3 docs/epic-mode/data/t04/validate.py

jq -r '[.investigators[].cards | keys[]] | unique[]' docs/epic-mode/data/t04/pool.json |
  (cd backend && stack exec -- ghc -package arkham-api \
    -e 'import qualified Arkham.PlayerCard as P' -e 'import qualified Arkham.Card.CardCode as C' \
    -e 'import qualified Data.Map.Strict as M' -e 'import qualified Data.Text as T' \
    -e 'do { ids <- lines <$> getContents; let {missing = [c | c <- ids, M.notMember (C.CardCode (T.pack c)) P.allPlayerCards]}; print (length ids, missing); if null missing then return () else fail "missing card definitions" }')
```

实际输出末行为 `PASS`；注册表返回 `(86,[])`。覆盖范围为不启用 Taboo、独立核算的两副数字卡组，以及交付的固定十轮菜单。随机改排、疲劳后的重新抽包、双人实机轮抽计时、卡组导出导入与包内效果的实战表现尚未验收。T05 可直接接入，D6 原型门仍待后续测试。Owner 与 Agent 实际总用时未计，预计 5 分钟可复核本条。

<a id="t05-evidence"></a>
## 2026-12-04 · D5 / T05 双人轮抽与 XP meter · 工程验收通过

**打开试玩。** 在本地分支 `acceptance/t05` 的仓库根目录运行 `python3 tools/epic-draft/serve.py`，用浏览器打开 `http://127.0.0.1:3000/` 并点“开始选牌”。Cloud 预览使用同一命令加 `--host 0.0.0.0`。轮抽本身只需 Python 3 和浏览器。每轮先 Roland、后 Daisy，选包后单独确认，可展开任一人的已选牌；最终确认后可分别下载两副牌和整次选择记录。[页面与启动器](../../tools/epic-draft/)

**版本。** 轮抽与原始实测证据提交为 `641e4e9fc7bbcd719855906c42cb90c4856aa48a`。启动器核验基线 `2991686e716efcaddf0ee87d8b0bd1d4c501e22b` 的 `pool.json`（SHA-256 `4e98499779970c4d592ce5caead2a3867f2afca14c393d25da3dff8e12957d56`）。页面通过调查员 ID 读取 `round_offers[轮次-1]`；每个选项显示牌名、等级、版号、整包 XP 和选前/选后累计代价。每次确认按角色重算职业、等级、同名上限、牌数和 XP。T04 固定菜单穷举复跑通过。[支持的构筑规则](data/t04/README.md)

| 调查员 | 各轮选择（第 1 至 10 轮） | 实测预览与队友状态 | 最终牌表 |
|---|---|---|---|
| Roland | A A C A C B B B B C | 第 6 轮 B 前线救护，7 → 10 XP、额外弱点 0 → 1；Daisy 保持 10 XP、额外 1 | 30 张主牌，18 XP；签名 01006、专属弱点 01007、基础 1 + 额外 1，共 34 张 |
| Daisy | A C B C A B B B A C | 第 7 轮 B 典籍检索，11 → 14 XP、额外弱点 1 → 1；Roland 保持 11 XP、额外 1 | 30 张主牌，21 XP；签名 01008、专属弱点 01009、基础 1 + 额外 2，共 35 张 |

两副牌确认时，从 T02 初版核心盒的十张实体基础弱点中无放回抽取。Roland 抽到 Amnesia（01096）、Haunted（01098）；Daisy 抽到 Paranoia（01097）、Hypochondria（01100）、Psychosis（01099）。归档导出可复用同一组弱点，新轮抽会重新抽取。`mainDecks` 是 30 张主牌的逐版计数，导出牌表的 `slots` 含签名及全部弱点。[20 次选择记录](evidence/t05/run/draft.json) · [Roland 导出](evidence/t05/run/01001.json) · [Daisy 导出](evidence/t05/run/01002.json)

**计时。** Codex 通过交互脚本逐次读取选项、输入 A/B/C 并最终确认，Playwright 将每次输入落实为 Chromium 的页面点击。浏览器用 `performance.timeOrigin + performance.now()` 记录首组三包渲染到两副牌表最终确认，实测 **83.519 秒**，含逐次操作与页面断言等待；下载、导入、建局在计时外。无人工输入的独立自动回放首次 **3.221 秒**，整理排版后复跑 **2.535 秒**，每次均核对 60 个选项预览、40 个确认后的角色状态。真人时长和趣味评价留给 Game Director。[交互及重放脚本](evidence/t05/play.py) · [自动回放输出](evidence/t05/run/replay.txt)

**实际导入。** 复用 T02 测试账号、原版引擎 `6ca3a2d89856daaabf76fd78cf28e8a340ddd604`、已有数据库，新开 Easy / Solo / 双人《The Gathering》。建局参数 `campaignId=null`、`scenarioId=01104`，对局 ID 为 `d3b18022-4a38-4481-a19b-e8716e98c6fa`。先从选包记录和固定卡库独立重算两副牌，再将下载的两份 JSON POST 到卡组接口。Roland 卡组 ID 为 `5821f0e4-df22-4000-a2a8-3f509920860f`，Daisy 为 `0918f53e-2c96-471d-9c58-9ae9833578e6`。API 回读时逐版逐张核对；同账号在两座选入对应卡组，正常设置进入第一轮，再将剧本 `mode.That.playerDecks` 的逐牌计数与导出比对，两次均完全一致。最终书房已揭示，步骤 8 为 `InvestigationPhase / InvestigatorTakesActionStep`，Roland 先手，双方各 5 资源、3 行动。仅对新局推进设置，保留原试玩存档。[导出哈希、API 回读、场内牌表与状态](evidence/t05/run/engine.jsonl)

**复现。** 以下命令在仓库根目录运行。第一段需要轮抽服务和 Python Playwright / Chromium（实测 156.0.8078.79）；第二段另需原版 API 3002 和前端 3011，使用确定的导出再次创建两副卡组和一个新局。[原版服务启动步骤](#t02-evidence)

```sh
evidence=docs/epic-mode/evidence/t05
out=$(mktemp -d)
python3 "$evidence/play.py" --replay "$evidence/run/draft.json" --out "$out/replay"

game_checkout=/workspace/ArkhamHorror
(cd "$game_checkout/frontend" && HARNESS_API_BASE=http://127.0.0.1:3002/api/v1 node harness/cli.mjs login >/dev/null)
python3 "$evidence/enter_game.py" --run "$evidence/run" --game-repo "$game_checkout" --out "$out/game.jsonl"
```

**失败与边界。** 本次交互、自动回放、导出及同局导入均通过。验收局停在首个调查行动前。随机改排、疲劳、新配包、完整剧本及真人体验尚未测。可进入 T06，D6 原型门仍待疲劳与种子测试。Owner 与 Agent 总工时未计。
