"""One command from approved script to finished reel; resumes from the first step whose output is missing.

    python -m reelkit reel <slug> [--from voice|prep|build|render|mix|qc]
    python -m reelkit approve <slug>
"""
import shutil
import sys
from pathlib import Path

from reelkit import build, mix, qc, voice
from reelkit.studio import Studio

STEPS = ("voice", "prep", "build", "render", "mix", "qc")


def _voice(d: Path, s: Studio):
    p = s.profile()
    voice.voiceover((d / "script.txt").read_text().strip(), d / "vo", s, p.respell if p else None)


RUNNERS = {
    "voice": _voice,
    "prep": lambda d, s: build.prep(d, s),
    "build": lambda d, s: build.build(d, s),
    "render": lambda d, s: build.render(d),
    "mix": lambda d, s: mix.mix(d, s),
    "qc": lambda d, s: qc.for_reel(d, s.review / f"{d.name}.mp4"),
}


def _done(step: str, d: Path, s: Studio) -> bool:
    return {
        "voice": (d / "vo.mp3").exists() and (d / "vo.json").exists(),
        "prep": (d / "comp/scenes.json").exists(),
        "build": (d / "comp/index.html").exists(),
        "render": (d / "comp/out/final.mp4").exists(),
        "mix": (s.review / f"{d.name}.mp4").exists(),
        "qc": (d / "qc.jpg").exists(),
    }[step]


def reel(slug: str, studio: Studio, start: str | None = None) -> Path:
    d = studio.scripts / slug
    if not (d / "reel.json").exists():
        raise FileNotFoundError(f"No reel.json in {d}. Write the script and edit plan first.")
    first = STEPS.index(start) if start else next((i for i, st in enumerate(STEPS) if not _done(st, d, studio)), len(STEPS))
    for step in STEPS[first:]:
        print(f"→ {step}", flush=True)
        RUNNERS[step](d, studio)
    return studio.review / f"{slug}.mp4"


def approve(slug: str, studio: Studio) -> Path:
    src, dst = studio.review / f"{slug}.mp4", studio.export / f"{slug}.mp4"
    studio.export.mkdir(parents=True, exist_ok=True)
    shutil.move(src, dst)
    return dst


def main(argv: list[str]) -> int:
    start = argv[argv.index("--from") + 1] if "--from" in argv else None
    out = reel(argv[0], Studio(), start)
    print("review:", out, "\nqc sheet:", Studio().scripts / argv[0] / "qc.jpg")
    return 0


def main_approve(argv: list[str]) -> int:
    print("ready to post:", approve(argv[0], Studio()))
    return 0
