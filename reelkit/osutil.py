"""Open a finished reel, a contact sheet or the checklist in the user's default app, on Mac or Windows.

    python -m reelkit open <path>

Only files inside my-studio/ with a media, image, text or page extension: never anything that could run.
"""
import os
import subprocess
import sys
from pathlib import Path

from reelkit.studio import Studio

SAFE = {".mp4", ".mov", ".m4v", ".mp3", ".wav", ".m4a", ".jpg", ".jpeg", ".png", ".html", ".txt", ".md", ".csv"}


class OpenError(ValueError):
    pass


def _launch(path: Path) -> None:
    if sys.platform == "win32":
        os.startfile(str(path))  # noqa: S606 (path vetted by open_path)
    elif sys.platform == "darwin":
        subprocess.run(["open", str(path)], check=False)
    else:
        subprocess.run(["xdg-open", str(path)], check=False)


def open_path(path, studio: Studio) -> Path:
    p = Path(path).expanduser()
    p = (p if p.is_absolute() else studio.root / p).resolve()
    if not p.is_file():
        raise OpenError(f"Not found: {path}")
    if not p.is_relative_to(studio.dir.resolve()):
        raise OpenError("I only open files inside my-studio/.")
    if p.suffix.lower() not in SAFE:
        raise OpenError(f"I don't open {p.suffix} files.")
    _launch(p)
    return p


def main(argv: list[str]) -> int:
    if not argv:
        print("usage: open <path inside my-studio>")
        return 2
    try:
        print(open_path(argv[0], Studio()))
    except OpenError as e:
        print(e)
        return 1
    return 0
