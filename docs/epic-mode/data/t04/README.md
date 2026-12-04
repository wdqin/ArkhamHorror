# T04 候选池与三张卡包

T05 的唯一运行时输入是同目录的 `pool.json`（UTF-8，`schema_version: 1`）。任选角色和轮次即可取出三个完整选项。以下从仓库根目录读取 Daisy 第 7 轮，依序输出 A/B/C 的包名、合计 XP 和三张牌的实际版本号。

```sh
jq -r --arg iid '01002' --argjson round 7 '
  .investigators[$iid] as $p | $p.round_offers[$round-1][] as $key |
  $p.packs[$key] | [.name, .xp, (.cards | join(","))] | @tsv
' docs/epic-mode/data/t04/pool.json
```

## T05 读取约定

| 字段 | 使用方式 |
|---|---|
| `investigators["01001" / "01002"]` | 经典 Roland / Daisy。每人独立维护选择、XP 与弱点。所有牌号保留前导零。 |
| `cards[code]` | 键是该印次的五位 ID。名称、副标题、卡包编码、等级和 XP 确认版本；职业、特质、槽位、同名上限和 `deckbuilding_access` 给出该调查员的准入依据。功能见 `role`，逐卡来源见 `source`。 |
| `cards[code].zone` | `core` 是本版固定候选，`experimental` 用于尝试其他构筑方向。两区均须选中卡包才进入主牌组。本版分区与配包均为手工设计。 |
| `round_offers[0..9]` | 下标从 0 起，每行给出三个包键，依序为 A/B/C。仅这十行的组合经过穷举。A/B/C 与 XP 档位的对应关系随轮次变化。 |
| `packs[key]` | `cards` 给出三张牌，各加一份；`name`、`synergy` 可供展示；`xp` 为选包增加的 XP。每轮三个档位各出现一次（0、1–2、3+）。 |
| `required_outside_30` | 十轮得到 30 张普通牌，再加原版签名牌、签名弱点，以及基础 1 张加额外 `floor(XP / 10)` 张随机基础弱点；选择弱点的时机与合法来源留给导出流程。 |

每张普通牌至少有一个允许的职业与等级组合。Roland 可取守护者/中立 0–5、探求者 0–2；Daisy 可取探求者/中立 0–5、潜修者 0–2。多职业满足其中一个入口即可。以英文原名合并不同版本后检查同名上限，例如古卷之书 01031 与 06279 合计最多两张。普通卡的每份 XP 等于印刷等级；池内唯一 Myriad 为 06023（0 XP，同名上限三），无需合并正 XP 购价。无 Taboo；每位调查员最高 49 XP，额外弱点依次为 0/1/2/3/4 张。双人各自构筑，以数字版可用牌数为准。见 [Standalone Mode](https://arkhamdb.com/rules#Standalone_Mode)、[Roland 牌背](https://arkhamdb.com/card/01001)、[Daisy 牌背](https://arkhamdb.com/card/01002)。

## 来源和证据

- 牌面数据来自仓库 `frontend/public/cards_en.json`。固定 Git 版本及 blob 在 `pool.json.catalog`。每张牌都有带版本号的 ArkhamDB 详情页。注册表另核对了 86 个不同牌号。复核命令见 [验证日志](../../04_VALIDATION_LOG.md#t04-evidence)。
- `published-sample.json` 保留 ArkhamDB 2025-10-01 至 10-14（含首尾）14 个日期接口返回的样本索引。共返回 143 条，筛选经典调查员（接受核心盒重印的正反面），排除平行面及带前一发布版本的记录，仅保留 Roland 6 副、Daisy 8 副。每条有日期、公开牌表 ID 和匹配的候选版号。按日可查原始 `slots`、`previous_deck`、`meta`；单副可按 ID 替换下面链接。见 [日期接口示例](https://arkhamdb.com/api/public/decklists/by_date/2025-10-01)、[Roland 57491](https://arkhamdb.com/api/public/decklist/57491)、[Daisy 57488](https://arkhamdb.com/api/public/decklist/57488)。
- 单卡入表频率为 `sample_decks_with_print / sample_decks`。同副主牌出现两份只计一副；只计精确版号。样本没有按作者去重，也没有限定 XP、模式或搭档。零表示这个窗口无人使用该版号；全社区频率、合并重印后的频率以及按功能 Top-K 均待验证。
- `feedback.json` 区分 Owner 的两次真实选择与用于复核的重建菜单、合成前序路径。T05 不用读这个文件来生成选项。固定牌序覆盖战斗、调查、支援、典籍及其他方向；盲选反馈未设为选包权重。

从仓库根目录运行 `python3 docs/epic-mode/data/t04/validate.py`，无需联网或第三方 Python 包。脚本校验固定卡库、入表计数、职业/等级、每条路径上的同名上限、包与牌数、XP 与两次示例。详见 [实测输出](../../evidence/t04/validation.txt)。平行调查员、Taboo、带购买折扣/正 XP Myriad/Exceptional/自定义升级的牌、永久卡与实体收藏数量约束均在本次支持范围以外。
