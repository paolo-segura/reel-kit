"""Regression tests for the whole-branch review findings."""
import json
import re
from pathlib import Path

import pytest

from reelkit import build, checklist, fetch, mix, pipeline, sanitize
from reelkit import spec as specmod
from reelkit.timing import Timing
from tests.fixtures.make_media import clip
from tests.reel_fixture import make_reel

ROOT = Path(__file__).resolve().parents[1]


def test_mix_output_named_after_folder_not_slug(studio):
    d = make_reel(studio, slug="t1", **{})
    spec = json.loads((d / "reel.json").read_text())
    spec["slug"] = "different-slug"
    (d / "reel.json").write_text(json.dumps(spec))
    build.prep(d, studio)
    info = build.build(d, studio)
    clip(d / "comp/out/final.mp4", seconds=info.duration, audio=False)
    assert mix.mix(d, studio) == studio.review / "t1.mp4"


def test_scene_starts_must_move_forward(studio, tmp_path):
    clip(studio.inbox / "a.mp4", seconds=6, audio=False)
    text = "Tikman mo muna. Then more. Tikman mo muna."
    al = {"chars": list(text), "starts": [i * .1 for i in range(len(text))], "ends": [i * .1 + .1 for i in range(len(text))]}
    p = tmp_path / "reel.json"
    p.write_text(json.dumps({"slug": "x", "title": "x", "hook": {"html": "h", "until": "Then"},
                             "scenes": [{"id": "a", "at": 0, "clip": "a.mp4"}, {"id": "b", "at": "Then", "clip": "a.mp4"},
                                        {"id": "c", "at": "Tikman mo muna", "clip": "a.mp4"}]}))
    with pytest.raises(specmod.SpecError, match="anchor"):
        specmod.resolve(specmod.load(p), Timing(al), studio)


def test_fill_short_never_loops_on_zero_length_filler(studio):
    clip(studio.inbox / "a.mp4", seconds=1, audio=False)
    clip(studio.inbox / "end.mp4", seconds=1, audio=False)
    studio.tags_csv.write_text("file,tags,note\nend.mp4,end-shot,\n")
    scenes = [specmod.Scene("a", 0.0, 5.0, studio.inbox / "a.mp4", 0.0, "normal")]
    lens = {studio.inbox / "a.mp4": 1.0, studio.inbox / "end.mp4": 0.0}
    out = specmod.fill_short(scenes, studio, ["end-shot"], clip_len=lambda p: lens[p])
    assert len(out) < 10 and out[-1].end == 5.0


def test_rerun_after_edit_rebuilds(studio, monkeypatch):
    d = make_reel(studio)
    calls = []
    for step in pipeline.STEPS:
        monkeypatch.setitem(pipeline.RUNNERS, step, lambda d_, s_, name=step: calls.append(name))
    pipeline.reel("t1", studio, start="voice")
    for f in ("comp/scenes.json", "comp/index.html", "comp/out/final.mp4", "qc.jpg"):
        (d / f).parent.mkdir(parents=True, exist_ok=True)
        (d / f).write_text("x")
    (studio.review / "t1.mp4").write_text("x")
    calls.clear()
    pipeline.reel("t1", studio)
    assert calls == []  # nothing changed → nothing to do
    (d / "script.txt").write_text("A new approved line.")
    pipeline.reel("t1", studio)
    assert calls[0] == "voice"


def test_same_filename_dropped_twice_gets_own_folder(studio, tmp_path):
    a = clip(tmp_path / "one" / "ScreenRecording.mov", seconds=1)
    b = clip(tmp_path / "two" / "ScreenRecording.mov", seconds=2)
    assert fetch.fetch(str(a), studio).slug != fetch.fetch(str(b), studio).slug


def test_settings_do_not_allow_arbitrary_python_or_env_reads():
    s = json.loads((ROOT / ".claude/settings.json").read_text())
    allow = " ".join(s["permissions"]["allow"])
    assert "python -c" not in allow
    assert "Read(my-studio/.env)" in s["permissions"].get("deny", [])


def test_sheet_subcommand(studio, tmp_path, monkeypatch):
    from reelkit.__main__ import main
    v = clip(tmp_path / "v.mp4", seconds=2)
    assert main(["sheet", str(v), str(tmp_path / "s.jpg")]) == 0 and (tmp_path / "s.jpg").exists()


def test_sanitize_flags_images_outside_site(tmp_path):
    (tmp_path / "sheet.jpg").write_bytes(b"\xff\xd8")
    (tmp_path / "site/img").mkdir(parents=True)
    (tmp_path / "site/img/setup.png").write_bytes(b"\x89PNG")
    found = sanitize.scan(tmp_path)
    assert [(f.path, f.rule) for f in found] == [("sheet.jpg", "media")]


def test_hook_stays_left_of_right_rail():
    css = (ROOT / "reelkit/assets/style.css").read_text()
    hook = re.search(r"\.hook \{(.*?)\}", css, re.S).group(1)
    assert int(re.search(r"right:(\d+)px", hook).group(1)) >= 200


def test_checklist_runs_doctor_once(studio, monkeypatch):
    n = []
    monkeypatch.setattr(checklist.doctor, "check", lambda root=None: n.append(1) or [])
    monkeypatch.setattr(checklist.voice, "key_ok", lambda s: (False, ""))
    monkeypatch.setattr(checklist.voice, "voice_ok", lambda s: (False, ""))
    monkeypatch.setenv("REELKIT_HOME", str(studio.root))
    checklist.main([])
    assert len(n) == 1


def test_update_command_asks_before_pip():
    text = (ROOT / ".claude/commands/update.md").read_text()
    assert "after a yes" in text and text.index("after a yes") < text.index("./rk install")
