"""Install the fixed playtest entry and its discovery instructions into a Cloud workspace."""
import argparse
import fcntl
from pathlib import Path

SOURCE = Path(__file__).resolve().parent
FILES = ("entry.py", "resume-owner.sh", "codex-https-relay.py")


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
                raise SystemExit(f"Existing file differs; preserved: {path}")
        for name in FILES:
            path = target / name
            if not path.exists():
                path.write_bytes((SOURCE / name).read_bytes())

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
        print(f"Installed {entry}; instructions: {guide}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, default=Path("/workspace"))
    install(parser.parse_args().workspace.resolve())
