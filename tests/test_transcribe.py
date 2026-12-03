import json

import pytest

from reelkit import transcribe
from tests.fixtures.make_media import clip

WORDS = [("Hello", 0.0, 0.4), ("there", 0.5, 0.9)]


def test_transcribe_uses_scribe_with_key(studio, tmp_path, monkeypatch):
    studio.set_env("ELEVENLABS_API_KEY", "k" * 20)
    calls = []
    monkeypatch.setattr(transcribe, "_scribe", lambda audio, key, language: calls.append(key) or ("Hello there", WORDS))
    v = clip(tmp_path / "ref" / "source.mp4", seconds=1)
    t = transcribe.transcribe(v, studio)
    assert t.engine == "scribe" and t.text == "Hello there" and t.words[1][0] == "there"
    assert json.loads((v.parent / "transcript.json").read_text())["engine"] == "scribe"
    assert (v.parent / "transcript.txt").read_text().strip() == "Hello there"


def test_transcribe_uses_cache(studio, tmp_path, monkeypatch):
    v = clip(tmp_path / "ref" / "source.mp4", seconds=1)
    (v.parent / "transcript.json").write_text(json.dumps({"text": "cached", "words": [], "engine": "scribe"}))
    monkeypatch.setattr(transcribe, "_scribe", lambda *a: pytest.fail("should not call"))
    assert transcribe.transcribe(v, studio).text == "cached"


def test_transcribe_falls_back_without_key(studio, tmp_path, monkeypatch):
    monkeypatch.setattr(transcribe, "_scribe", lambda *a: pytest.fail("no key, no scribe"))
    monkeypatch.setattr(transcribe, "_whisper", lambda audio, language: ("Hello there", WORDS))
    t = transcribe.transcribe(clip(tmp_path / "ref" / "source.mp4", seconds=1), studio)
    assert t.engine == "whisper"


def test_transcribe_no_engine_explains(studio, tmp_path, monkeypatch):
    def no_whisper(audio, language):
        raise ImportError("faster_whisper")
    monkeypatch.setattr(transcribe, "_whisper", no_whisper)
    with pytest.raises(transcribe.TranscribeError, match="ElevenLabs key"):
        transcribe.transcribe(clip(tmp_path / "ref" / "source.mp4", seconds=1), studio)
