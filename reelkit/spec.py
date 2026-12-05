"""A reel's edit plan (my-studio/scripts/<slug>/reel.json): hook, scenes anchored to VO phrases, cards, sources.

Phrase anchors: 0, "END", "a phrase", or ["anchor phrase", "phrase"] (= the phrase's first match after the anchor).
Clips are paths inside the B-roll inbox; nothing outside it is ever used.
"""
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import NamedTuple

from reelkit import broll
from reelkit.media import duration
from reelkit.studio import Studio
from reelkit.timing import Timing

LOOKS = {"normal", "raw", "dim"}


class SpecError(ValueError):
    pass


@dataclass
class ReelSpec:
    slug: str
    title: str
    hook: dict
    scenes: list[dict]
    music: str | None = None
    cards: list[dict] = field(default_factory=list)
    sources: list[dict] = field(default_factory=list)
    chips: list[dict] = field(default_factory=list)
    mute_captions: list[list] = field(default_factory=list)
    display: dict = field(default_factory=dict)
    end_pad: float = 1.0
    hook_top: int | None = None


class Scene(NamedTuple):
    id: str
    start: float
    end: float
    clip: Path
    in_point: float
    look: str


def _safe_clip(rel: str, where: str) -> str:
    p = Path(rel)
    # Judge the path by both Mac and Windows rules: "/x", "\\x", "C:x" and "..\\x" all escape the inbox on one or the other.
    posix, win = PurePosixPath(rel), PureWindowsPath(rel)
    if p.is_absolute() or posix.anchor or win.anchor or ".." in posix.parts or ".." in win.parts:
        raise SpecError(f"{where}: clip {rel!r} must be a path inside your B-roll inbox (no '..' or absolute paths)")
    return p.as_posix()


def load(path: Path) -> ReelSpec:
    try:
        d = json.loads(Path(path).read_text())
    except json.JSONDecodeError as e:
        raise SpecError(f"{path}: not valid JSON ({e})") from None
    for k in ("slug", "title", "hook", "scenes"):
        if k not in d:
            raise SpecError(f"reel.json is missing '{k}'")
    if not isinstance(d["hook"], dict) or not {"html", "until"} <= set(d["hook"]):
        raise SpecError("hook needs 'html' and 'until'")
    if not d["scenes"]:
        raise SpecError("scenes is empty")
    for i, s in enumerate(d["scenes"]):
        for k in ("id", "at", "clip"):
            if k not in s:
                raise SpecError(f"scenes[{i}] is missing '{k}'")
        s["clip"] = _safe_clip(s["clip"], f"scenes[{i}]")
        if s.get("look", "normal") not in LOOKS:
            raise SpecError(f"scenes[{i}].look must be one of {sorted(LOOKS)}")
    ids = [s["id"] for s in d["scenes"]]
    if len(ids) != len(set(ids)):
        raise SpecError("scene ids must be unique")
    known = {k: d[k] for k in ReelSpec.__dataclass_fields__ if k in d}
    return ReelSpec(**known)


def at(p, tm: Timing, total: float) -> float:
    if p == "END":
        return total
    if p in (0, "0", 0.0):
        return 0.0
    if isinstance(p, list):
        return tm.w(p[1], after=p[0])
    return tm.w(p)


def resolve(spec: ReelSpec, tm: Timing, studio: Studio) -> list[Scene]:
    total = tm.end(spec.end_pad)
    starts = [at(s["at"], tm, total) for s in spec.scenes]
    for k in range(1, len(starts)):
        if starts[k] <= starts[k - 1]:
            raise SpecError(f"scenes[{k}] ({spec.scenes[k]['id']}) starts before the scene above it. Its phrase is probably "
                            f"said more than once: use [\"anchor phrase\", \"phrase\"] to pick the later one.")
    return [Scene(s["id"], starts[k], starts[k + 1] if k + 1 < len(starts) else total, studio.inbox / s["clip"],
                  float(s.get("in", 0)), s.get("look", "normal"))
            for k, s in enumerate(spec.scenes)]


def fill_short(scenes: list[Scene], studio: Studio, end_tags: list[str], clip_len=duration) -> list[Scene]:
    """A clip that runs out would freeze. Slide its in-point back, then cut to the user's end-shot clips (rotating)."""
    pool = [studio.inbox / c.file for c in broll.index(studio) if not c.missing and set(c.tags) & {t.lower() for t in end_tags}]
    used, turn, out = {s.clip for s in scenes}, 0, []
    for s in scenes:
        have = clip_len(s.clip)
        off = s.in_point
        if s.end - s.start > have - off:
            off = max(0.0, have - (s.end - s.start))
        cut = min(s.end, s.start + have - off)
        out.append(s._replace(end=round(cut, 3), in_point=off))
        part = 0
        while s.end - cut > .05:
            if not pool:
                print(f"RUNOUT {s.id} at {cut:.1f}s: clip too short and no end-shot clips tagged; give this line its own scene",
                      file=sys.stderr)
                out[-1] = out[-1]._replace(end=s.end)
                break
            print(f"RUNOUT {s.id} at {cut:.1f}s: filled with an end-shot clip; give this line its own scene", file=sys.stderr)
            pool = [p for p in pool if clip_len(p) > .2]
            if not pool:
                out[-1] = out[-1]._replace(end=s.end)
                break
            turn %= len(pool)
            fresh = [p for p in pool[turn:] + pool[:turn] if p not in used]
            pick = fresh[0] if fresh else pool[turn % len(pool)]
            turn = (turn + 1) % len(pool)
            used.add(pick)
            stop = min(s.end, cut + clip_len(pick) - .1)
            if stop <= cut + .05:  # defensive: never spin without moving forward
                out[-1] = out[-1]._replace(end=s.end)
                break
            part += 1
            out.append(Scene(f"{s.id}-f{part}", round(cut, 3), round(stop, 3), pick, 0.0, s.look))
            cut = stop
    return out
