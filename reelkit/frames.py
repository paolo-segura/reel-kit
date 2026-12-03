"""Contact sheet of a video's opening and every 10 s, for reading a reference's visuals."""
import tempfile
from pathlib import Path

from PIL import Image

from reelkit.media import duration, ffmpeg

TILE = (270, 480)


def default_times(dur: float) -> list[float]:
    ts = [0.0, 1.0, 2.0, 3.0] + [float(t) for t in range(10, int(dur) + 1, 10)]
    return [t for t in ts if t < dur]


def grab(video: Path, t: float, out: Path) -> Path:
    ffmpeg("-ss", f"{t:.3f}", "-i", video, "-frames:v", "1", out)
    return out


def main(argv: list[str]) -> int:
    print(contact_sheet(Path(argv[0]), Path(argv[1]) if len(argv) > 1 else Path(argv[0]).with_name("sheet.jpg")))
    return 0


def contact_sheet(video: Path, out: Path, times: list[float] | None = None, cols: int = 6) -> Path:
    times = times if times is not None else default_times(duration(video))
    tmp = Path(tempfile.mkdtemp())
    tiles = [Image.open(grab(video, t, tmp / f"{i}.png")).convert("RGB").resize(TILE) for i, t in enumerate(times)]
    cols = max(1, min(cols, len(tiles)))
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (TILE[0] * cols, TILE[1] * rows))
    for i, im in enumerate(tiles):
        sheet.paste(im, ((i % cols) * TILE[0], (i // cols) * TILE[1]))
    sheet.save(out)
    return Path(out)
