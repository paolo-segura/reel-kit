"""Bring a reference video in: a YouTube/IG/TikTok link (via yt-dlp) or a file the user drops in.

    python -m reelkit fetch <url-or-file>
"""
import hashlib
import json
import re
import shutil
import subprocess
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

from reelkit.studio import Studio

NEEDS_FILE = ("I couldn't download that link (Instagram and TikTok often block downloads). "
              "Save the reel to your phone or screen-record it, AirDrop it to this laptop, "
              "then drag the file in here and I'll use that instead.")


@dataclass
class FetchResult:
    ok: bool
    slug: str
    video: Path | None = None
    info: dict = field(default_factory=dict)
    needs_file: bool = False
    message: str = ""


def slugify(text: str, limit: int = 40) -> str:
    t = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    t = re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:limit].strip("-")
    return t or hashlib.sha1(text.encode()).hexdigest()[:8]


def url_slug(url: str) -> str:
    path = re.sub(r"^https?://(www\.)?", "", url).split("?")[0].rstrip("/")
    tail = path.split("/")[-1]
    return f"{slugify(tail, 30)}-{hashlib.sha1(url.encode()).hexdigest()[:6]}"


def _run_ytdlp(url: str, out_dir: Path) -> tuple[bool, str]:
    r = subprocess.run([sys.executable, "-m", "yt_dlp", "--no-playlist", "-f", "mp4/bestvideo+bestaudio/best", "--merge-output-format", "mp4",
                        "--write-info-json", "-o", str(out_dir / "source.%(ext)s"), url],
                       capture_output=True, text=True)
    return r.returncode == 0, (r.stderr or r.stdout)[-500:]


def fetch(url_or_path: str, studio: Studio) -> FetchResult:
    studio.ensure()
    local = Path(url_or_path).expanduser()
    if local.is_file():
        with open(local, "rb") as f:
            digest = hashlib.sha1(f.read(1 << 20) + str(local.stat().st_size).encode()).hexdigest()[:6]
        slug = f"{slugify(local.stem, 30)}-{digest}"
        d = studio.references / slug
        d.mkdir(parents=True, exist_ok=True)
        shutil.copy(local, d / "source.mp4")
        return FetchResult(True, slug, d / "source.mp4", {"source": local.name})
    slug = url_slug(url_or_path)
    d = studio.references / slug
    d.mkdir(parents=True, exist_ok=True)
    if (d / "source.mp4").exists():
        return FetchResult(True, slug, d / "source.mp4", _info(d))
    ok, log = _run_ytdlp(url_or_path, d)
    if not ok or not (d / "source.mp4").exists():
        return FetchResult(False, slug, None, {"url": url_or_path, "log": log}, needs_file=True, message=NEEDS_FILE)
    return FetchResult(True, slug, d / "source.mp4", _info(d))


def _info(d: Path) -> dict:
    f = d / "source.info.json"
    if not f.exists():
        return {}
    raw = json.loads(f.read_text())
    return {k: raw.get(k) for k in ("title", "uploader", "webpage_url", "duration", "view_count", "like_count")}


def main(argv: list[str]) -> int:
    r = fetch(argv[0], Studio())
    print(json.dumps({"ok": r.ok, "slug": r.slug, "video": str(r.video) if r.video else None,
                      "needs_file": r.needs_file, "message": r.message, "info": r.info}, indent=1, ensure_ascii=False))
    return 0 if r.ok else 1
