# T01 · 原版与开发基线

验收日期为 2026-12-03（北京时间）。以下路径以仓库根目录为起点。设计参数见 [02_DESIGN_BASELINE.md](02_DESIGN_BASELINE.md)，实测结果见 [04_VALIDATION_LOG.md](04_VALIDATION_LOG.md#t01-evidence)。

## 版本与来源

| 用途 | 仓库 | 固定提交 |
|---|---|---|
| 原版构建与试用对照 | 实际 checkout 来自 `wdqin/ArkhamHorror`，其 GitHub parent 为 `halogenandtoast/ArkhamHorror`。本地 `work` 和 `origin/main` 指向该提交，上游也可按 SHA 查询 | `6ca3a2d89856daaabf76fd78cf28e8a340ddd604` |
| 本次审查的开发源码 | 同一 checkout 的 `dev`，审查开始时与 `origin/dev` 一致 | `b6dbd3ea7d72b218c17f1b5cdcc6b4af63e05a32` |
| Homebrew 指南参照 | 原作者仓库的后续版本，仅用于阅读扩展约定 | `7f1e094bd407b90c9cd177d8f20046a3a9c1202a` |

定位依据为 `git remote get-url origin`、`git rev-parse HEAD origin/main`、`git reflog show HEAD --date=iso-strict` 和 GitHub 仓库的 parent 元数据。编译日志未内嵌 SHA，原版构建归属由 reflog 和文件时间交叉确定。旧会话提及的 `4bedb28ef` 在本地对象库中无法解析，不能据此认证旧 Phase 0 实现。[原版提交](https://github.com/halogenandtoast/ArkhamHorror/commit/6ca3a2d89856daaabf76fd78cf28e8a340ddd604) · [开发源码](https://github.com/wdqin/ArkhamHorror/commit/b6dbd3ea7d72b218c17f1b5cdcc6b4af63e05a32)

## 复现入口

**浏览器试用。** 现有 Cloud 实例上打开 `http://127.0.0.1:3000/`。Vite preview 提供原版 `frontend/dist`，代理 API 到 3002；数据库位于本机 5433。实测到登录、查看已有 Solo 战役和刷新恢复。预览地址单独不能说明正在运行哪个 Git 提交。上游 README 另提供 Docker 快速安装，安装后用 `docker compose up -d` 打开同一端口。其安装脚本跟随上游 main，Compose 的游戏镜像标签为 `latest`。本次没有运行快速安装或下载整套卡图。[README](../../README.md) · [Compose 配置](../../docker-compose.yml)

**固定源码。** 在新目录检出下列版本即可复核，现有试玩工作区不需要切换。此处为复现命令，本次读取了已有 checkout。

```sh
git clone --no-checkout https://github.com/wdqin/ArkhamHorror.git arkham-t01
cd arkham-t01
git switch --detach 6ca3a2d89856daaabf76fd78cf28e8a340ddd604
git rev-parse HEAD
```

开发线复核时把 SHA 换为表中的 `b6dbd3ea…` 全值。环境实测为 Debian 13 x86_64、Node 24.22.3、npm 11.19.1、Stack 3.7.1、GHC 9.12.2、Docker Compose 2.40.3、PostgreSQL 14.6；浏览器为 Chromium 156。后端 resolver 为 `nightly-2025-12-30`，保留 `backend/stack.yaml.lock` 和 `frontend/package-lock.json`。Cloud 构建还使用 libpq、PCRE3、ncurses、NUMA 开发库及基本 C 编译工具。Sqitch 用于原生数据库迁移，已有 Compose 方案由 `migrate.sh` 执行迁移。

| 步骤 | 命令与运行位置 | 已有证据 |
|---|---|---|
| 原版前端 | `frontend/` 下执行 `npm ci`、`npm run build` | 安装脚本使用独立缓存，日志记录安装 429 个包、Vite 构建 10.63 秒 |
| 原版 API 与测试程序 | `backend/` 下执行下方 Stack 构建命令 | 链接并安装 API，完成 291 个构建动作；构建命令带 `--no-run-tests` |
| 原版后端测试 | 已有日志记录另行运行 `arkham-api` 的 `spec`，参数为 `+RTS -N4 -RTS`；下方提供同配置复跑命令 | 576 例、0 失败，15.1912 秒；日志未保留完整外层测试命令 |
| 已合并的开发前端 | `frontend/` 下运行 `npm run tc`、`npm test`，另以 Vite 构建到独立目录 | 类型检查通过、3/3 测试通过；构建 16.05 秒。末次微调后复查了类型与测试 |
| 已合并的开发后端 | `backend/` 下执行 `stack --lock-file error-on-write --no-terminal build arkham-api:lib -j2` | 中止前日志到 686/6644。单独检查 Enemy/Runner 时缓存接口的 unit ID 不匹配；该 SHA 的整库编译、后端测试仍未确认 |

```sh
# 在 backend/ 下，已有 Cloud 环境可先在仓库根目录 source tmp/cloud-setup/activate.sh
stack --lock-file error-on-write --no-terminal --jobs 4 build --fast \
  --ghc-options '-DDEVELOPMENT -j4' arkham-api:exe:arkham-api arkham-api:test:spec --no-run-tests
stack --lock-file error-on-write --no-terminal --jobs 4 test --fast \
  --ghc-options '-DDEVELOPMENT -j4' arkham-api:test:spec --test-arguments='+RTS -N4 -RTS'
```

**已有 Cloud 的启动方式。** 该实例保留了 `tmp/cloud-setup/`，不随 Git 分发。在仓库根目录运行 `bash tmp/cloud-setup/start-game.sh` 会检查或启动数据库、迁移、API 和前端，并检查设置 JSON。单独启动 API 的入口是 `bash tmp/cloud-setup/start-api.sh`；从 `frontend/` 运行 `node /workspace/work/arkham-acceptance/serve-preview.mjs` 可提供已构建的 dist。本次复用了运行中的服务，未重新启动。数据库与 API 只需一套，不要在正在试玩的库上初始化。

**新机器的源码启动顺序。** 安装上述工具，准备独立 PostgreSQL。根 README 的原生路线是在空库执行 `createdb arkham-horror-backend`，再进入 `migrations/` 执行 `sqitch deploy db:pg:arkham-horror-backend`。准备好指向该库的 `DATABASE_URL` 和本地生成的 `JWT_SECRET` 后，按上表构建，在 `backend/arkham-api/` 运行 `HOST=127.0.0.1 PORT=3002 DEVELOPMENT=true stack exec -- arkham-api`。另开终端在 `frontend/` 运行 `npm run serve -- --host 127.0.0.1 --port 3000 --strictPort`。核对首页、`/health` 和 `/api/v1/site-settings`，最后一项应可解析为含 `assetHost` 的 JSON 对象。此为新机器复现步骤，未在第二台空白机器演练。README 另列 `stack setup`、`stack build --fast`、`npm install`、`make api.watch`；这些入口本次没有重跑。

也可按本机验证过的数据库拓扑复现。在新 checkout 的独立数据库环境中，先准备 Compose 所需的本机密码文件 `config/postgres_password.txt`（Git 已忽略），选择空闲的 `DB_PORT`，然后在根目录运行 `docker compose -p arkham-t01 up -d --wait db`、`docker compose -p arkham-t01 run --rm migrate`。源码 API 的数据库连接使用该端口、用户 `arkham_pg_user`、库名 `arkham-horror-backend` 与本机密码。Cloud 的 `start-db.sh` 采用相同服务和迁移程序，多了一份只读挂载的本地覆盖配置；实测容器镜像为 `postgres:14.6-alpine`。

## 开发、测试与 Homebrew 指南

| 查阅位置 | 与本任务有关的内容 |
|---|---|
| [根 README](../../README.md)、[后端 README](../../backend/arkham-api/README.md)、[后端 Makefile](../../backend/Makefile) | 本地依赖、建库与服务入口。后端 README 的测试示例使用旧包名 `arkham-horror-backend`，实际 Stack target 是 `arkham-api:test:spec`。Makefile 末尾重复定义了带 file-watch 的 test 目标 |
| [Haskell CI](../../.github/workflows/haskell.yml)、[浏览器测试指南](../../frontend/harness/README.md) | CI 固定 Stack/GHC、安装 PCRE、用 `stack test --system-ghc` 执行测试。harness 提供登录、对局、fixture 与浏览器核验流程；查阅 CI 定义不等于已触发 CI |
| [上游 Homebrew 指南，固定阅读版本](https://github.com/halogenandtoast/ArkhamHorror/blob/7f1e094bd407b90c9cd177d8f20046a3a9c1202a/docs/homebrew.md) | 在原版与 dev 的 Git 树中均无 `docs/homebrew.md`。后续上游要求后端放在 `Arkham/Homebrew/<Campaign>/`、前端放在 `frontend/homebrew/<campaign>/`，使用独立卡号，保持官方卡牌行为。当前固定版本缺少该指南所述目录，尚无依据认定可直接采用自动注册机制 |

**仓库结构。** `backend/arkham-api/library/Arkham/` 内有 Card、Campaign、Scenario、Modifier、Window 等规则模块，`library/Api/` 提供服务接口；`backend/arkham-api/tests/` 是 Hspec 用例。Vue/Vite 客户端位于 `frontend/src/`，原版 fixture 位于 `frontend/harness/fixtures/decks/`。数据库初始化、增量迁移分别见 `setup.sql`、`migrations/` 和 `migrate.sh`。Epic 项目文档位于 `docs/epic-mode/`。

**许可与资产。** 固定树未找到全仓 LICENSE/COPYING，当前材料无法确认全仓代码的再发布授权。根 README 将游戏图文版权归于 Fantasy Flight Games，插画权利归各创作者，项目为非官方同人作品。卡图默认从 CDN 加载，全量离线资源约 2.9 GB。本次仅在已有环境验证，没有打包或分发这些资产。`frontend/public/audio/LICENSE-Kenney-impact-sounds.txt` 的 CC0 仅覆盖其中指明的音效。[版权说明](../../README.md#copyright-disclaimer) · [音效许可](../../frontend/public/audio/LICENSE-Kenney-impact-sounds.txt)

## 估算与已知阻塞

| 范围 | 计划估算或限制 |
|---|---|
| Owner 核验 | 预计 5–10 分钟，可核对两个 SHA、构建日志末行、HTTP 结果与任务勾选。实际用时未计 |
| Agent 复核 | 有缓存预留 10–30 分钟读日志和做冒烟。全新 Linux 环境预留 1–3 小时供工具链、依赖、Haskell 冷构建与排错；为规划区间，未测冷启动总时长 |
| 后续开发 | dev 全后端仍待同配置构建和测试；避免混用不同 Stack 参数生成的接口缓存。旧 `4bedb28ef` 缺失限制历史比对。下载依赖、可用磁盘与编译缓存影响冷启动耗时 |
| 项目边界 | Homebrew 机制的版本差异留给 T03 技术实验。代码与资产的公开分发授权未确认。T02 尚缺独立剧本进入正式回合的证据。这些限制不妨碍定位和运行已验收的原版基线 |
