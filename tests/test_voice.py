import base64
from types import SimpleNamespace as NS

import pytest

from reelkit import voice


class FakeTTS:
    def __init__(self, fail=None):
        self.calls, self.fail = [], fail

    def convert_with_timestamps(self, voice_id, text, model_id, voice_settings):
        if self.fail:
            raise RuntimeError(self.fail)
        self.calls.append(text)
        n = len(text)
        al = NS(characters=list(text), character_start_times_seconds=[i * .1 for i in range(n)],
                character_end_times_seconds=[i * .1 + .1 for i in range(n)])
        return NS(audio_base_64=base64.b64encode(b"ID3fake").decode(), alignment=al)


def setup(studio, monkeypatch, tts):
    studio.set_env("ELEVENLABS_API_KEY", "sk_" + "a1" * 20)
    studio.set_env("ELEVENLABS_VOICE_ID", "voice123")
    monkeypatch.setattr(voice, "_client", lambda key: NS(text_to_speech=tts))


def test_respell_alignment_matches_original(studio, monkeypatch, tmp_path):
    tts = FakeTTS()
    setup(studio, monkeypatch, tts)
    mp3, al = voice.voiceover("Kangen Water", tmp_path / "vo", studio, respell={"Kangen": "Kanggen"})
    assert tts.calls == ["Kanggen Water"]
    assert "".join(al["chars"]) == "Kangen Water"
    assert all(b >= a for a, b in zip(al["ends"], al["ends"][1:]))
    assert al["ends"][-1] == pytest.approx(1.3)  # last char of the 13-char spoken text
    assert mp3.read_bytes() == b"ID3fake" and (tmp_path / "vo.json").exists()


def test_multiple_respells_same_text(studio, monkeypatch, tmp_path):
    tts = FakeTTS()
    setup(studio, monkeypatch, tts)
    text = "Kangen at K8, Kangen ulit"
    _, al = voice.voiceover(text, tmp_path / "vo", studio, respell={"Kangen": "Kanggen", "K8": "K-Eight"})
    assert tts.calls == ["Kanggen at K-Eight, Kanggen ulit"]
    assert "".join(al["chars"]) == text
    assert len(al["starts"]) == len(al["ends"]) == len(text)


def test_respell_only_whole_words(studio, monkeypatch, tmp_path):
    tts = FakeTTS()
    setup(studio, monkeypatch, tts)
    voice.voiceover("KangenWater Kangen", tmp_path / "vo", studio, respell={"Kangen": "Kanggen"})
    assert tts.calls == ["KangenWater Kanggen"]


def test_cache_hit_skips_client(studio, monkeypatch, tmp_path):
    tts = FakeTTS()
    setup(studio, monkeypatch, tts)
    voice.voiceover("Hello", tmp_path / "a", studio)
    voice.voiceover("Hello", tmp_path / "b", studio)
    assert tts.calls == ["Hello"] and (tmp_path / "b.mp3").exists()


def test_key_never_in_exception_message(studio, monkeypatch, tmp_path):
    key = "sk_" + "a1" * 20
    setup(studio, monkeypatch, FakeTTS(fail=f"401 invalid api key {key}"))
    with pytest.raises(voice.VoiceError) as e:
        voice.voiceover("Hello", tmp_path / "vo", studio)
    assert key not in str(e.value)


def test_missing_voice_id_explains(studio, tmp_path):
    studio.set_env("ELEVENLABS_API_KEY", "sk_" + "a1" * 20)
    with pytest.raises(voice.VoiceError, match="voice"):
        voice.voiceover("Hello", tmp_path / "vo", studio)


def test_cli_key_from_stdin_is_saved_masked(studio, monkeypatch, capsys):
    import io
    key = "sk_" + "b2" * 20
    monkeypatch.setattr("sys.stdin", io.StringIO(key + "\n"))
    voice.main(["key"])
    out = capsys.readouterr().out
    assert studio.env("ELEVENLABS_API_KEY") == key and key not in out and "…" in out


def test_cli_use_voice_id(studio, capsys):
    voice.main(["use", "abc123"])
    assert studio.env("ELEVENLABS_VOICE_ID") == "abc123"
