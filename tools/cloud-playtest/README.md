# Arkham 固定试玩入口

在任一对话运行 `python3 tools/cloud-playtest/entry.py`。只有看到 `READY https://codex-play.arkhorali.xyz/` 才交付试玩链接。入口同时检查首页标题、健康接口、设置 JSON，每次使用实时响应。

- 公网健康时直接复用，检查端只需 Python 3。
- 公网异常时，仅登记的原 Cloud 实例可复用 5433 数据库，按需恢复 3002 API、3000 前端和一个轮询客户端。源实例需要 T01 已安装的运行时、已有数据库容器和数据卷，以及运行时变量 `ARKHAM_RELAY_TOKEN`。锁文件位于原工作目录。前端仅额外允许固定域名。启动器会等待公网恢复约三分钟。
- 其他实例收到 `OWNER_OFFLINE_OR_UNREACHABLE` 时，由原实例执行同一条命令。网络异常不授权接管，复制快照不转移存档所有权。临时公网故障会报告 `PUBLIC_PENDING`，可以重复运行。
- 新对话的启动说明可写成“需要试玩时运行 Arkham 固定入口的 entry.py，仅在 READY 后返回固定域名”。不同 Cloud 实例应从发布的环境配置或持久化代码来源取得本目录。此流程不依赖在新对话重贴客户端或令牌。原实例休眠期间，独立实例无法自行唤醒它。需要常驻可用时，须把游戏服务和数据库迁到持续运行的主机并另行验收存档。

### 配置到新对话的默认工作目录

在 **Arkham-Epic-Mode 环境的设置工作区**运行本目录的 `python3 install-workspace.py`，再保存并发布包含这些文件的快照。安装器将四份运行文件放到 `/workspace/work/playtest-ops/tools/cloud-playtest/`，把固定域名及运行方式写入 `/workspace/AGENTS.md`，保留已有的其他指引。它可以重复执行。只在普通对话中运行会修正该实例。发布后用全新的对话验证：开头应能读到该工作区指引，输入“启动 Arkham 试玩”后应输出固定域名的 READY。

## 从新对话发布 T05

游戏仓库的 `playtest/t05` 分支记录希望上线的提交，`ops/playtest-entry` 提供发布工具。登记的存档实例运行入口后，每 30 秒检查一次发布分支。它从 Git 读取轮抽 HTML、JS、CSS、固定菜单和弱点数据，按提交号生成静态文件，再切换 `/epic/t05/`。已经打开的轮抽页面继续使用同一提交的资源。数据库和游戏后端继续由原实例提供。

在新对话里，可以说「把 T05 的〈完整提交号〉更新到固定试玩入口，核对线上版本后给我链接」。新对话需要 Git 分支推送权限和包含目标提交及历史的游戏仓库。已安装新版入口的工作区，从游戏仓库执行以下命令，将 `SHA` 设为用户指定的完整提交号。

```bash
python3 /workspace/work/playtest-ops/tools/cloud-playtest/release-t05.py request "$SHA" --repo "$PWD"
```

仍使用旧快照时，可在游戏仓库执行以下命令，从独立目录调用同一工具。此路径无需发布快照或复制中转令牌。

```bash
ops_dir=$(mktemp -d)
git clone --depth=1 --single-branch --branch ops/playtest-entry https://github.com/wdqin/ArkhamHorror.git "$ops_dir"
python3 "$ops_dir/tools/cloud-playtest/release-t05.py" request "$SHA" --repo "$PWD"
```

`REQUESTED` 表示分支已接受提交。`READY <SHA> <URL>` 表示线上版本清单、稳定入口 HTML、各项资源字节和原游戏三个接口均已通过检查。将命令中的 `request` 改成 `verify` 可只复核。分支仅接受快进推送；回退已上线的改动可在该分支上用 `git revert` 生成新提交，再提交发布请求。若原实例休眠，发布请求保留在分支上，重新打开原任务运行 `entry.py` 后会处理。后端、数据库迁移和更换 T04 固定菜单需单独发布。

### 首次公网验收 · 2026-12-04

- 目标提交 `15b843449c74f36a621c49538cc17e7d30c8a029`。在独立 Git 工作目录，以非所有者实例标识、移除中转令牌后发起发布。固定域名返回同一提交的 READY，首页、健康检查和设置接口均为 200，设置 JSON 解析成功。此测试模拟了新对话的发布端。
- Chromium 156 通过公网轮抽入口回放十轮。脚本输出 `PASS 20 confirmations, 60 option previews, 40 post-pick meters; elapsedMs = 2595`。两人各导出 30 张主牌，Roland 18 XP、含必需牌及额外弱点共 34 张，Daisy 21 XP、共 35 张。2.595 秒是自动回放的选择用时。
- 复现时在目标版本的游戏仓库运行下列命令。若 Cloud 环境要求出站代理，可用一个将环境 HTTPS 代理传给 Chromium 的启动脚本替换可执行文件路径。

```bash
python3 docs/epic-mode/evidence/t05/play.py \
  --url https://codex-play.arkhorali.xyz/epic/t05/ --chromium /usr/bin/chromium \
  --replay docs/epic-mode/evidence/t05/run/draft.json --out "$(mktemp -d)"
```

- 初测能取到版本号，但完整卡池传输发生中转批次重试和超时。将每批事件上限从 8 降到 2 后，完整资源校验和浏览器回放通过。保留按完整文件验收，避免仅凭版本号交付链接。
- 发布后只读核对原 T05 对局 `d3b18022-4a38-4481-a19b-e8716e98c6fa`，仍在首个调查阶段，第 8 步；原 T02 对局 `17d9d80a-93dc-4d3d-9e3f-538b04526875` 仍在第 12 步。后端版本为 `6ca3a2d89856daaabf76fd78cf28e8a340ddd604`。本次公网复测覆盖到导出，导入独立对局的原验收记录保存在游戏提交的 `docs/epic-mode/evidence/t05/`。
