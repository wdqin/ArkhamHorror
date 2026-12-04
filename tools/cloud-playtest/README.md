# Arkham 固定试玩入口

在任一对话运行 `python3 tools/cloud-playtest/entry.py`。只有看到 `READY https://codex-play.arkhorali.xyz/` 才交付试玩链接。入口同时检查首页标题、健康接口、设置 JSON，每次使用实时响应。

- 公网健康时直接复用，检查端只需 Python 3。
- 公网异常时，仅登记的原 Cloud 实例可复用 5433 数据库，按需恢复 3002 API、3000 前端和一个轮询客户端。源实例需要 T01 已安装的运行时、已有数据库容器和数据卷，以及运行时变量 `ARKHAM_RELAY_TOKEN`。锁文件位于原工作目录。前端仅额外允许固定域名。启动器会等待公网恢复约三分钟。
- 其他实例收到 `OWNER_OFFLINE_OR_UNREACHABLE` 时，由原实例执行同一条命令。网络异常不授权接管，复制快照不转移存档所有权。临时公网故障会报告 `PUBLIC_PENDING`，可以重复运行。
- 新对话的启动说明可写成“需要试玩时运行 Arkham 固定入口的 entry.py，仅在 READY 后返回固定域名”。不同 Cloud 实例应从发布的环境配置或持久化代码来源取得本目录。此流程不依赖在新对话重贴客户端或令牌。原实例休眠期间，独立实例无法自行唤醒它。需要常驻可用时，须把游戏服务和数据库迁到持续运行的主机并另行验收存档。

### 配置到新对话的默认工作目录

在 **Arkham-Epic-Mode 环境的设置工作区**运行本目录的 `python3 install-workspace.py`，再保存并发布包含这些文件的快照。安装器将三份运行文件放到 `/workspace/work/playtest-ops/tools/cloud-playtest/`，把固定域名及运行方式写入 `/workspace/AGENTS.md`，保留已有的其他指引。它可以重复执行。只在普通对话中运行会修正该实例。发布后用全新的对话验证：开头应能读到该工作区指引，输入“启动 Arkham 试玩”后应输出固定域名的 READY。
