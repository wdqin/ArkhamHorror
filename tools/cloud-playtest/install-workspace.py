"""Install the fixed playtest entry and its discovery instructions into a Cloud workspace."""
import argparse
import fcntl
import hashlib
import tempfile
from pathlib import Path

SOURCE = Path(__file__).resolve().parent
FILES = ("release-t05.py", "resume-owner.sh", "codex-https-relay.py", "entry.py")
# Permit an upgrade of the previously published entry while preserving local edits.
OLD_DIGESTS = {
    "entry.py": "9962cb94f2014d9530118d1197cb8a1f4e0f7e0a362c8fdd3557d04b592e45d2",
    "resume-owner.sh": "9380b14ad116062256a3bb43771f245f0ba5ab3d2c6a1b5c75ed0d38256614d4",
    "codex-https-relay.py": "9ba66dff7129c8e57b656219af50a919a9348b172ae6c8378687a886444efe35",
}


def install(workspace):
    work = workspace / "work"
    work.mkdir(parents=True, exist_ok=True)
    with (work / ".arkham-entry-install.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        target = work / "playtest-ops/tools/cloud-playtest"
        target.mkdir(parents=True, exist_ok=True)
        for name in FILES:
            path = target / name
            if path.exists() and path.read_bytes() != (SOURCE / name).read_bytes():
                if hashlib.sha256(path.read_bytes()).hexdigest() != OLD_DIGESTS.get(name):
                    raise SystemExit(f"Existing file differs; preserved: {path}")
        for name in FILES:
            path = target / name
            data = (SOURCE / name).read_bytes()
            if not path.exists() or path.read_bytes() != data:
                with tempfile.NamedTemporaryFile(dir=target, delete=False) as tmp:
                    tmp.write(data)
                Path(tmp.name).replace(path)

        entry = target / "entry.py"
        guide = workspace / "AGENTS.md"
        block = (
            "# Arkham Horror 试玩入口\n\n"
            "当用户要启动、恢复或验收 Arkham Epic Mode 公网试玩时，运行\n"
            f"`python3 {entry}`。\n"
            "仅在当前检查输出 READY 后给出固定链接 https://codex-play.arkhorali.xyz/ 。\n"
            "已有服务优先；独立新实例仅检查公网。保留原存档，并由登记的 Cloud 实例负责恢复后端和中转。\n"
        )
        existing = guide.read_text() if guide.exists() else ""
        if block.strip() not in existing:
            with guide.open("a") as handle:
                handle.write(("\n\n" if existing else "") + block)
        release_block = (
            "当用户明确要求发布 T05 轮抽版本时，从包含目标提交的完整 Git 仓库运行 "
            f"`python3 {target / 'release-t05.py'} request <完整提交号>`。"
            "独立实例通过 Git 提交发布请求，由持有存档的实例切换轮抽页面。"
            "请在带有目标提交号的 READY 后交付 T05 试玩地址。"
        )
        if release_block not in guide.read_text():
            with guide.open("a") as handle:
                handle.write("\n" + release_block + "\n")
        print(f"Installed {entry}; instructions: {guide}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, default=Path("/workspace"))
    install(parser.parse_args().workspace.resolve())
