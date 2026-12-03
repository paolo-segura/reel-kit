import csv

from reelkit import broll
from reelkit.media import probe
from tests.fixtures.make_media import clip


def rows(studio):
    with open(studio.tags_csv, newline="") as f:
        return {r["file"]: r for r in csv.DictReader(f)}


def test_new_clip_gets_blank_tag_row(studio):
    clip(studio.inbox / "pour.MOV", seconds=1)
    clips = broll.index(studio)
    assert [c.file for c in clips] == ["pour.MOV"]
    assert rows(studio)["pour.MOV"]["tags"] == ""
    c = clips[0]
    assert c.orientation == "vertical" and (c.w, c.h) == (1080, 1920) and 0.9 < c.duration < 1.2


def test_existing_tags_preserved(studio):
    clip(studio.inbox / "a.mp4", seconds=1)
    broll.index(studio)
    studio.tags_csv.write_text("file,tags,note\na.mp4,pour; end-shot,nice light\n")
    clip(studio.inbox / "b.mp4", seconds=1)
    clips = {c.file: c for c in broll.index(studio)}
    assert clips["a.mp4"].tags == ["pour", "end-shot"] and clips["a.mp4"].note == "nice light"
    assert rows(studio)["a.mp4"]["tags"] == "pour; end-shot"


def test_filename_with_space_emoji_enye(studio):
    clip(studio.inbox / "sub dir" / "bote ñ 🍵.MOV", seconds=1)
    clips = broll.index(studio)
    assert clips[0].file == "sub dir/bote ñ 🍵.MOV"
    assert broll.find(studio, "") == [] and rows(studio)["sub dir/bote ñ 🍵.MOV"]


def test_find_by_tag(studio):
    clip(studio.inbox / "a.mp4", seconds=1)
    broll.index(studio)
    studio.tags_csv.write_text("file,tags,note\na.mp4,End-Shot,\n")
    assert [c.file for c in broll.find(studio, "end-shot")] == ["a.mp4"]


def test_hdr_detected_and_converted(studio, tmp_path):
    clip(studio.inbox / "hlg.mov", seconds=1, hdr=True)
    c = broll.index(studio)[0]
    assert c.hdr
    out = broll.to_sdr(studio.inbox / c.file, tmp_path / "sdr.mp4")
    v = next(s for s in probe(out)["streams"] if s["codec_type"] == "video")
    assert v.get("color_transfer") == "bt709"


def test_missing_file_marked(studio):
    clip(studio.inbox / "a.mp4", seconds=1)
    broll.index(studio)
    (studio.inbox / "a.mp4").unlink()
    c = broll.index(studio)
    assert c[0].file == "a.mp4" and c[0].missing
