"""Is this laptop ready? Lists every tool the kit needs, with the exact fix for anything missing.

    python -m reelkit doctor [--json]
"""
import json
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

from reelkit.studio import KIT_ROOT


@dataclass(frozen=True)
class Check:
    id: str
    ok: bool
    detail: str
    fix: str


SYNCED = ("Documents", "Desktop", "Library/Mobile Documents")


def _python_version() -> tuple[int, int]:
    return sys.version_info[:2]


def _runs(cmd: list[str]) -> bool:
    try:
        return subprocess.run(cmd, capture_output=True, timeout=180).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def _tool(id_, binary, fix, label):
    found = shutil.which(binary)
    return Check(id_, bool(found), found or f"{label} not found", "" if found else fix)


def check(root: Path | None = None) -> list[Check]:
    root = Path(root or KIT_ROOT)
    out = [
        _tool("brew", "brew", 'Install Homebrew: /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"', "Homebrew"),
        _tool("git", "git", "xcode-select --install", "git"),
    ]
    v = _python_version()
    out.append(Check("python", v >= (3, 11), f"Python {v[0]}.{v[1]}", "" if v >= (3, 11) else "brew install python@3.12"))
    out += [
        _tool("ffmpeg", "ffmpeg", "brew install ffmpeg", "ffmpeg"),
        _tool("ffprobe", "ffprobe", "brew install ffmpeg", "ffprobe"),
        _tool("node", "node", "brew install node", "Node.js"),
        _tool("npx", "npx", "brew install node", "npx"),
        _tool("ytdlp", "yt-dlp", "brew install yt-dlp", "yt-dlp"),
    ]
    hf = bool(shutil.which("npx")) and _runs(["npx", "--yes", "hyperframes", "--version"])
    out.append(Check("hyperframes", hf, "HyperFrames renderer" + ("" if hf else " not working"),
                     "" if hf else "npx --yes hyperframes --version   (needs Node; first run downloads it)"))
    home = Path.home()
    synced = any(root.is_relative_to(home / s) for s in SYNCED)
    out.append(Check("location", not synced, str(root),
                     "Move the kit to ~/reel-kit (iCloud folders freeze video files): mv <current folder> ~/reel-kit" if synced else ""))
    return out


def main(argv: list[str]) -> int:
    checks = check()
    if "--json" in argv:
        print(json.dumps([asdict(c) for c in checks], indent=1))
    else:
        for c in checks:
            print(f"{'✅' if c.ok else '❌'} {c.id:<12} {c.detail}" + (f"\n   fix: {c.fix}" if c.fix else ""))
    return 0 if all(c.ok for c in checks) else 1
