import sys
import pytest
import stat

from reelkit.studio import Studio, masked

PROFILE = """# My profile

```yaml
mode: kangen
name: Ana
languages: [tagalog, english]
cta: "Message me TUBIG"
respell: {Kangen: Kanggen}
end_tags: [end-shot, pour]
banned: ["cures", "FDA approved"]
```

Free prose about Ana's story.
"""


def test_ensure_creates_tree(tmp_path, monkeypatch):
    monkeypatch.setenv("REELKIT_HOME", str(tmp_path))
    s = Studio()
    s.ensure()
    for d in (s.inbox, s.references, s.scripts, s.vo, s.music, s.review, s.export, s.cache):
        assert d.is_dir() and d.is_relative_to(tmp_path / "my-studio")


@pytest.mark.skipif(sys.platform == "win32", reason="Windows has no POSIX modes; the user profile folder is private by ACL")
def test_set_env_mode_600_and_roundtrip(studio):
    studio.set_env("ELEVENLABS_API_KEY", "abc123")
    studio.set_env("ELEVENLABS_VOICE_ID", "v1")
    studio.set_env("ELEVENLABS_API_KEY", "xyz789")
    assert studio.env("ELEVENLABS_API_KEY") == "xyz789"
    assert studio.env("ELEVENLABS_VOICE_ID") == "v1"
    assert stat.S_IMODE(studio.env_path.stat().st_mode) == 0o600


def test_env_missing_returns_none(studio):
    assert studio.env("NOPE") is None


def test_profile_parses_yaml_block(studio):
    studio.profile_md.write_text(PROFILE)
    p = studio.profile()
    assert p.mode == "kangen" and p.name == "Ana"
    assert p.respell == {"Kangen": "Kanggen"}
    assert p.end_tags == ["end-shot", "pour"] and "cures" in p.banned


def test_profile_missing_returns_none(studio):
    assert studio.profile() is None


def test_masked_never_shows_more_than_4():
    assert masked("sk_abcdefgh1234") == "…1234"
    assert masked("ab") == "…"
    assert masked("") == "…"
