import subprocess
from pathlib import Path

from reelkit import doctor


def fake_env(monkeypatch, missing=(), pyver=(3, 12)):
    monkeypatch.setattr(doctor.shutil, "which", lambda n: None if n in missing else f"/opt/homebrew/bin/{n}")
    monkeypatch.setattr(doctor, "_python_version", lambda: pyver)
    monkeypatch.setattr(doctor, "_runs", lambda cmd: cmd[0] not in missing)


def by_id(checks):
    return {c.id: c for c in checks}


def test_missing_ffmpeg_gives_brew_fix(monkeypatch, tmp_path):
    fake_env(monkeypatch, missing={"ffmpeg"})
    c = by_id(doctor.check(platform="darwin", root=Path.home() / "reel-kit"))["ffmpeg"]
    assert not c.ok and c.fix == "brew install ffmpeg"


def test_python_too_old_fails(monkeypatch):
    fake_env(monkeypatch, pyver=(3, 9))
    assert not by_id(doctor.check(platform="darwin", root=Path.home() / "reel-kit"))["python"].ok


def test_all_tools_present_ok(monkeypatch):
    fake_env(monkeypatch)
    checks = doctor.check(platform="darwin", root=Path.home() / "reel-kit")
    assert all(c.ok for c in checks), [c for c in checks if not c.ok]
    assert {c.id for c in checks} == {"brew", "git", "python", "ffmpeg", "ffprobe", "node", "npx", "ytdlp", "hyperframes", "location"}


def test_location_flags_documents_and_icloud(monkeypatch):
    fake_env(monkeypatch)
    for bad in ("Documents/reel-kit", "Desktop/reel-kit", "Library/Mobile Documents/com~apple~CloudDocs/reel-kit"):
        c = by_id(doctor.check(platform="darwin", root=Path.home() / bad))["location"]
        assert not c.ok and "~/reel-kit" in c.fix, bad


def test_location_ok_home(monkeypatch):
    fake_env(monkeypatch)
    assert by_id(doctor.check(platform="darwin", root=Path.home() / "reel-kit"))["location"].ok
