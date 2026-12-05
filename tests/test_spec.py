import json

import pytest

from reelkit import spec as specmod
from reelkit.timing import PhraseNotFound, Timing
from tests.fixtures.make_media import clip

TEXT = "Hello there world. Kumusta ka na? Tikman mo muna."


def alignment(text=TEXT, step=0.1):
    return {"chars": list(text), "starts": [i * step for i in range(len(text))],
            "ends": [i * step + step for i in range(len(text))]}


def write_spec(tmp_path, **over):
    d = {"slug": "t1", "title": "Test", "hook": {"html": "Hello!", "until": "world"},
         "scenes": [{"id": "a", "at": 0, "clip": "a.mp4"}, {"id": "b", "at": "Kumusta", "clip": "b.mp4", "in": 0.5}],
         "end_pad": 1.0}
    d.update(over)
    p = tmp_path / "reel.json"
    p.write_text(json.dumps(d))
    return p


def test_phrase_not_found_suggests_nearest():
    with pytest.raises(PhraseNotFound) as e:
        Timing(alignment()).w("Kumusta ka ba")
    assert "Kumusta ka" in e.value.nearest and "Kumusta ka ba" in str(e.value)


def test_phrase_after_anchor():
    tm = Timing(alignment("na sa na"))
    assert tm.w("na", after="sa") == pytest.approx(0.6 + 0.12)


def test_scene_boundaries_follow_phrases(studio, tmp_path):
    clip(studio.inbox / "a.mp4", seconds=6, audio=False)
    clip(studio.inbox / "b.mp4", seconds=6, audio=False)
    tm = Timing(alignment())
    scenes = specmod.resolve(specmod.load(write_spec(tmp_path)), tm, studio)
    assert scenes[0].start == 0 and scenes[0].end == scenes[1].start == tm.w("Kumusta")
    assert scenes[-1].end == tm.end(1.0) and scenes[1].clip == studio.inbox / "b.mp4" and scenes[1].in_point == 0.5


def test_short_clip_slides_then_fills_from_end_tags(studio, tmp_path):
    clip(studio.inbox / "a.mp4", seconds=6, audio=False)
    clip(studio.inbox / "b.mp4", seconds=1, audio=False)
    clip(studio.inbox / "end.mp4", seconds=6, audio=False)
    studio.tags_csv.write_text("file,tags,note\nend.mp4,end-shot,\n")
    tm = Timing(alignment())
    scenes = specmod.resolve(specmod.load(write_spec(tmp_path)), tm, studio)
    out = specmod.fill_short(scenes, studio, ["end-shot"])
    b, filler = out[1], out[2]
    assert b.in_point == 0 and b.end == pytest.approx(b.start + 1.0, abs=0.05)
    assert filler.clip == studio.inbox / "end.mp4" and filler.start == b.end and filler.end == pytest.approx(tm.end(1.0))


def test_fill_never_uses_paths_outside_inbox(tmp_path):
    for bad in ("../x.mp4", "/tmp/x.mp4", "C:/x.mp4", "C:x.mp4", "\\x.mp4", "..\\x.mp4", "\\\\server\\share\\x.mp4", "a/../../x.mp4"):
        p = write_spec(tmp_path, scenes=[{"id": "a", "at": 0, "clip": bad}])
        with pytest.raises(specmod.SpecError, match="inbox"):
            specmod.load(p)


def test_load_validates_missing_hook(tmp_path):
    p = write_spec(tmp_path)
    d = json.loads(p.read_text())
    del d["hook"]
    p.write_text(json.dumps(d))
    with pytest.raises(specmod.SpecError, match="hook"):
        specmod.load(p)
