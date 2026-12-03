"""Pre-publish scan: nothing of Paolo's (keys, voice, paths, names, footage) may reach the public repo.

    python -m reelkit sanitize [root]     exits 1 on any finding
"""
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

SKIP_DIRS = {"my-studio", ".git", ".venv", "__pycache__", ".pytest_cache", ".superpowers", "node_modules", ".vercel"}
SKIP_FILES = {".sanitize-allow", ".sanitize-private"}
MEDIA = {".mp4", ".mov", ".m4v", ".mp3", ".wav", ".m4a", ".aac", ".webm", ".mkv",
         ".jpg", ".jpeg", ".png", ".heic", ".webp", ".gif"}
MEDIA_OK = ("site/", "reelkit/assets/")  # the guide site's own screenshots and bundled fonts/templates
TEXT_LIMIT = 2_000_000

# Generic rules only. Owner-specific patterns (voice IDs, names, places) live in the gitignored
# .sanitize-private file, one "rule<TAB>regex" per line, so this public file never contains them.
RULES = [
    ("api_key", re.compile(r"\bsk_[0-9a-f]{32,}\b|\bxi-api-key\s*[:=]\s*['\"][^'\"]{8,}")),
    ("home_path", re.compile(r"/Users/(?!you\b|<)[A-Za-z0-9._-]+/")),
]
PRIVATE_FILE = ".sanitize-private"


def _private_rules(root: Path):
    f = root / PRIVATE_FILE
    if not f.exists():
        return []
    out = []
    for line in f.read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            rule, rx = line.split("\t", 1)
            out.append((rule.strip(), re.compile(rx.strip(), re.I)))
    return out


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    rule: str
    excerpt: str


def _git_files(root: Path):
    """Tracked + untracked-not-ignored files when root is a git repo, else None."""
    if not (root / ".git").exists():
        return None
    r = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                       capture_output=True)
    if r.returncode:
        return None
    return {Path(x) for x in r.stdout.decode().split("\0") if x}


def _files(root: Path):
    listed = _git_files(root)
    for p in sorted(root.rglob("*")):
        if listed is not None and p.relative_to(root) not in listed:
            continue
        rel = p.relative_to(root)
        if p.is_file() and not (set(rel.parts[:-1]) & SKIP_DIRS) and rel.name not in SKIP_FILES:
            yield p, rel


def scan(root: Path) -> list[Finding]:
    root = Path(root)
    allow_file = root / ".sanitize-allow"
    allow = {l.strip() for l in allow_file.read_text().splitlines() if l.strip()} if allow_file.exists() else set()
    all_rules = RULES + _private_rules(root)
    out = []
    for p, rel in _files(root):
        if p.suffix.lower() in MEDIA and not rel.as_posix().startswith(MEDIA_OK):
            out.append(Finding(str(rel), 0, "media", p.name))
            continue
        if p.suffix.lower() in MEDIA:
            continue
        if p.stat().st_size > TEXT_LIMIT:
            continue
        try:
            text = p.read_text()
        except UnicodeDecodeError:
            continue
        for n, line in enumerate(text.splitlines(), 1):
            if line.strip() in allow:
                continue
            for rule, rx in all_rules:
                if m := rx.search(line):
                    out.append(Finding(str(rel), n, rule, line.strip()[:120]))
    return out


def main(argv: list[str]) -> int:
    root = Path(argv[0]) if argv else Path(__file__).resolve().parents[1]
    found = scan(root)
    for f in found:
        print(f"{f.path}:{f.line}  [{f.rule}]  {f.excerpt}")
    print("sanitize: clean" if not found else f"sanitize: {len(found)} finding(s)")
    return 1 if found else 0
