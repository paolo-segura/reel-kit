from types import SimpleNamespace as NS

import pytest

from reelkit import build, mix, music
from reelkit.media import probe
from tests.fixtures.make_media import clip, tone
from tests.reel_fixture import make_reel


def silent_render(studio, **over):
    d = make_reel(studio, **over)
    build.prep(d, studio)
    info = build.build(d, studio)
    clip(d / "comp/out/final.mp4", seconds=info.duration, audio=False)
    return d, info


def audio_stream(path):
    return next(s for s in probe(path)["streams"] if s["codec_type"] == "audio")


def test_mix_loudness_and_format(studio):
    d, info = silent_render(studio)
    out = mix.mix(d, studio)
    a = audio_stream(out)
    assert out == studio.review / "t1.mp4"
    assert a["codec_name"] == "aac" and a["sample_rate"] == "48000"
    assert abs(float(probe(out)["format"]["duration"]) - info.duration) < 0.15


def test_no_music_uses_synth_bed(studio, monkeypatch):
    calls = []
    real = mix.sfx.music_bed
    monkeypatch.setattr(mix.sfx, "music_bed", lambda *a, **k: calls.append(1) or real(*a, **k))
    d, _ = silent_render(studio)
    mix.mix(d, studio)
    assert calls


def test_named_music_used_when_present(studio, monkeypatch):
    monkeypatch.setattr(mix.sfx, "music_bed", lambda *a, **k: pytest.fail("should use the track"))
    tone(studio.music / "indie-bedroom.mp3", seconds=30)
    d, _ = silent_render(studio, music="indie-bedroom")
    assert mix.mix(d, studio).exists()


def test_music_shorter_than_reel_does_not_crash(studio):
    tone(studio.music / "short.mp3", seconds=1)
    d, info = silent_render(studio, music="short")
    out = mix.mix(d, studio)
    assert abs(float(probe(out)["format"]["duration"]) - info.duration) < 0.15


def test_generate_bank_skips_existing(studio, monkeypatch):
    composed = []
    fake = NS(music=NS(compose=lambda prompt, music_length_ms, force_instrumental: composed.append(prompt) or iter([b"ID3", b"x"])))
    monkeypatch.setattr(music, "_client", lambda key: fake)
    studio.set_env("ELEVENLABS_API_KEY", "sk_" + "a1" * 20)
    (studio.music / "lofi-morning.mp3").write_bytes(b"old")
    made = music.generate_bank(studio, ["lofi-morning", "indie-folk"])
    assert [p.name for p in made] == ["indie-folk.mp3"] and len(composed) == 1
    assert (studio.music / "indie-folk.mp3").read_bytes() == b"ID3x"
    assert music.names(studio) == ["indie-folk", "lofi-morning"]
