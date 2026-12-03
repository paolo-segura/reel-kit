"""Small ffprobe/ffmpeg helpers shared by the engine."""
import json
import subprocess
from pathlib import Path


def probe(path: Path) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)],
                       capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def duration(path: Path) -> float:
    return float(probe(path)["format"].get("duration") or 0)


def ffmpeg(*args: str) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, args)], check=True)
