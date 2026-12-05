"""Is this laptop ready? Lists every tool the kit needs, with the exact fix for anything missing.

    python -m reelkit doctor [--json]
"""
import importlib.util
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


SYNCED = ("Documents", "Desktop", "Library/Mobile Documents")  # iCloud on Mac; OneDrive takes these over on Windows

# Install commands per platform. Windows uses winget (built into Windows 10/11); a new tool needs Claude restarted.
FIX = {
    "darwin": {"git": "xcode-select --install", "python": "brew install python@3.12", "ffmpeg": "brew install ffmpeg",
               "node": "brew install node"},
    "win32": {"git": "winget install -e --id Git.Git", "python": "winget install -e --id Python.Python.3.12",
              "ffmpeg": "winget install -e --id Gyan.FFmpeg", "node": "winget install -e --id OpenJS.NodeJS.LTS"},
}
RESTART = "   (then close and reopen Claude so it sees the new tool)"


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


def check(root: Path | None = None, platform: str | None = None) -> list[Check]:
    root = Path(root or KIT_ROOT)
    win = (platform or sys.platform) == "win32"
    fix = {k: v + (RESTART if win else "") for k, v in FIX["win32" if win else "darwin"].items()}
    if win:
        out = [_tool("winget", "winget", "Install 'App Installer' from the Microsoft Store (it adds winget)", "winget")]
    else:
        out = [_tool("brew", "brew", 'Install Homebrew: /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"', "Homebrew")]
    out.append(_tool("git", "git", fix["git"], "git"))
    v = _python_version()
    out.append(Check("python", v >= (3, 11), f"Python {v[0]}.{v[1]}", "" if v >= (3, 11) else fix["python"]))
    yt = importlib.util.find_spec("yt_dlp") is not None
    out += [
        _tool("ffmpeg", "ffmpeg", fix["ffmpeg"], "ffmpeg"),
        _tool("ffprobe", "ffprobe", fix["ffmpeg"], "ffprobe"),
        _tool("node", "node", fix["node"], "Node.js"),
        _tool("npx", "npx", fix["node"], "npx"),
        Check("ytdlp", yt, "yt-dlp (Python package)" + ("" if yt else " missing"), "" if yt else "./rk install"),
    ]
    npx = shutil.which("npx")
    hf = bool(npx) and _runs([npx, "--yes", "hyperframes", "--version"])
    out.append(Check("hyperframes", hf, "HyperFrames renderer" + ("" if hf else " not working"),
                     "" if hf else "npx --yes hyperframes --version   (needs Node; first run downloads it)"))
    home = Path.home()
    synced = any(root.is_relative_to(home / s) for s in SYNCED) or (win and any(p.startswith("OneDrive") for p in root.parts))
    where = "OneDrive" if win else "iCloud"
    out.append(Check("location", not synced, str(root),
                     f"Move the kit to ~/reel-kit ({where} folders freeze video files): mv <current folder> ~/reel-kit" if synced else ""))
    return out


def main(argv: list[str]) -> int:
    checks = check()
    if "--json" in argv:
        print(json.dumps([asdict(c) for c in checks], indent=1))
    else:
        for c in checks:
            print(f"{'✅' if c.ok else '❌'} {c.id:<12} {c.detail}" + (f"\n   fix: {c.fix}" if c.fix else ""))
    return 0 if all(c.ok for c in checks) else 1
