"""The user's B-roll inbox: clips dropped from their phone + tags.csv (file, tags, note) they or Claude fill in.

    python -m reelkit broll [tag]      index the inbox (and list clips with a tag)
"""
import csv
import json
import re
import shutil
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

from reelkit.media import ffmpeg, probe
from reelkit.studio import Studio

VIDEO = {".mov", ".mp4", ".m4v"}
SDR_VF = ("scale=in_color_matrix=bt2020:out_color_matrix=bt709,eq=contrast=1.06:saturation=1.12,format=yuv420p,"
          "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709")


@dataclass
class Clip:
    file: str
    duration: float = 0.0
    w: int = 0
    h: int = 0
    orientation: str = ""
    hdr: bool = False
    tags: list[str] = field(default_factory=list)
    note: str = ""
    missing: bool = False


def split_tags(s: str) -> list[str]:
    return [t.strip().lower() for t in re.split(r"[;,]", s or "") if t.strip()]


def _read_tags(studio: Studio) -> dict[str, dict]:
    if not studio.tags_csv.exists():
        return {}
    with open(studio.tags_csv, newline="", encoding="utf-8") as f:
        return {r["file"]: r for r in csv.DictReader(f) if r.get("file")}


def _write_tags(studio: Studio, rows: dict[str, dict]) -> None:
    with open(studio.tags_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["file", "tags", "note"])
        w.writeheader()
        for name in sorted(rows):
            r = rows[name]
            w.writerow({"file": name, "tags": r.get("tags", ""), "note": r.get("note", "")})


def _meta(path: Path, cache: dict) -> dict:
    st = path.stat()
    key = f"{st.st_size}:{int(st.st_mtime)}"
    hit = cache.get(str(path))
    if hit and hit.get("key") == key:
        return hit
    d = probe(path)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), {})
    w, h = int(v.get("width", 0)), int(v.get("height", 0))
    rot = abs(int((v.get("side_data_list") or [{}])[0].get("rotation", 0) or 0))
    if rot in (90, 270):
        w, h = h, w
    trc = v.get("color_transfer", "") or ""
    m = {"key": key, "duration": float(d["format"].get("duration") or 0), "w": w, "h": h,
         "hdr": "arib" in trc or "2084" in trc}
    cache[str(path)] = m
    return m


def index(studio: Studio) -> list[Clip]:
    studio.ensure()
    meta_file = studio.inbox / "meta.json"
    cache = json.loads(meta_file.read_text()) if meta_file.exists() else {}
    rows = _read_tags(studio)
    found = {}
    for p in sorted(studio.inbox.rglob("*")):
        if p.is_file() and p.suffix.lower() in VIDEO and not p.name.startswith("."):
            found[p.relative_to(studio.inbox).as_posix()] = p
    clips = []
    for name in sorted(set(found) | set(rows)):
        r = rows.setdefault(name, {"file": name, "tags": "", "note": ""})
        c = Clip(name, tags=split_tags(r.get("tags", "")), note=r.get("note", "") or "")
        if name in found:
            m = _meta(found[name], cache)
            c.duration, c.w, c.h, c.hdr = m["duration"], m["w"], m["h"], m["hdr"]
            c.orientation = "vertical" if c.h > c.w else "horizontal" if c.w > c.h else "square"
        else:
            c.missing = True
        clips.append(c)
    _write_tags(studio, rows)
    meta_file.write_text(json.dumps(cache, indent=1, ensure_ascii=False))
    return clips


def find(studio: Studio, tag: str) -> list[Clip]:
    tag = tag.strip().lower()
    return [c for c in index(studio) if tag and tag in c.tags and not c.missing]


def to_sdr(src: Path, dst: Path) -> Path:
    """iPhone HDR (HLG/PQ) clips wash the whole render grey; convert them to SDR bt709. SDR clips are copied."""
    v = next((s for s in probe(src)["streams"] if s["codec_type"] == "video"), {})
    trc = v.get("color_transfer", "") or ""
    if "arib" in trc or "2084" in trc:
        ffmpeg("-i", src, "-an", "-map_metadata", "-1", "-vf", SDR_VF, "-c:v", "libx264", "-crf", "16",
               "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", dst)
    else:
        shutil.copy(src, dst)
    return Path(dst)


def main(argv: list[str]) -> int:
    s = Studio()
    clips = find(s, argv[0]) if argv else index(s)
    untagged = sum(1 for c in clips if not c.tags and not c.missing)
    for c in clips:
        print(f"{'MISSING ' if c.missing else ''}{c.file}  {c.duration:.1f}s {c.orientation}{' HDR' if c.hdr else ''}  "
              f"[{', '.join(c.tags)}] {c.note}")
    print(f"{len(clips)} clips, {untagged} untagged → add tags in my-studio/broll-inbox/tags.csv (or ask Claude)")
    return 0
