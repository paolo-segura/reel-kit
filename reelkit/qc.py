"""QC sheet of a finished reel with Instagram's red zones tinted, so text over buttons is caught before posting."""
import json
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

from reelkit.frames import TILE, grab

ZONES = [(0, 0, 1080, 290), (0, 1535, 1080, 1920), (895, 960, 1080, 1535)]


def default_times(scenes: list, cues: dict) -> list[float]:
    ts = {round((st + en) / 2, 2) for _, st, en, *_ in scenes}
    ts |= {round(t + 0.5, 2) for t, *_ in cues.get("cues", [])}
    return sorted(ts)


def sheet(mp4: Path, out: Path, times: list[float], cols: int = 6) -> Path:
    tmp = Path(tempfile.mkdtemp())
    tiles = []
    for i, t in enumerate(times):
        im = Image.open(grab(mp4, t, tmp / f"{i}.png")).convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
        for z in ZONES:
            d.rectangle(z, fill=(255, 0, 0, 60), outline=(255, 0, 0, 255), width=4)
        d.text((20, 300), f"{t:.1f}s", fill="yellow")
        tiles.append(im.resize(TILE))
    cols = max(1, min(cols, len(tiles)))
    rows = (len(tiles) + cols - 1) // cols
    canvas = Image.new("RGB", (TILE[0] * cols, TILE[1] * rows))
    for i, im in enumerate(tiles):
        canvas.paste(im, ((i % cols) * TILE[0], (i // cols) * TILE[1]))
    canvas.save(out)
    return Path(out)


def for_reel(reel_dir: Path, mp4: Path) -> Path:
    comp = Path(reel_dir) / "comp"
    scenes = json.loads((comp / "scenes.json").read_text())
    cues = json.loads((comp / "cues.json").read_text())
    return sheet(mp4, Path(reel_dir) / "qc.jpg", default_times(scenes, cues))
