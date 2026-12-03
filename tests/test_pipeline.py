import json

from reelkit import pipeline, qc
from tests.reel_fixture import make_reel


def test_reel_resumes_from_missing_step(studio, monkeypatch):
    d = make_reel(studio)
    calls = []
    for step in pipeline.STEPS:
        monkeypatch.setitem(pipeline.RUNNERS, step, lambda d_, s_, name=step: calls.append(name))
    # vo.mp3 + vo.json exist from the fixture, so voice is skipped
    pipeline.reel("t1", studio)
    assert calls == ["prep", "build", "render", "mix", "qc"]


def test_reel_from_forces_step(studio, monkeypatch):
    make_reel(studio)
    calls = []
    for step in pipeline.STEPS:
        monkeypatch.setitem(pipeline.RUNNERS, step, lambda d_, s_, name=step: calls.append(name))
    pipeline.reel("t1", studio, start="voice")
    assert calls[0] == "voice"


def test_approve_moves_file(studio):
    (studio.review / "t1.mp4").write_bytes(b"x")
    out = pipeline.approve("t1", studio)
    assert out == studio.export / "t1.mp4" and out.exists() and not (studio.review / "t1.mp4").exists()


def test_qc_default_times_cover_cards():
    scenes = [["a", 0, 4, "x", 0, "normal"], ["b", 4, 10, "x", 0, "normal"]]
    cues = {"cues": [[6.0, "tick", .25]]}
    ts = qc.default_times(scenes, cues)
    assert 2.0 in ts and 7.0 in ts and 6.5 in ts and ts == sorted(ts)


import pytest  # noqa: E402

from reelkit.media import probe  # noqa: E402


@pytest.mark.slow
def test_full_pipeline_real(studio):
    make_reel(studio)
    out = pipeline.reel("t1", studio)
    streams = {s["codec_type"] for s in probe(out)["streams"]}
    assert streams == {"video", "audio"} and (studio.scripts / "t1/qc.jpg").exists()
