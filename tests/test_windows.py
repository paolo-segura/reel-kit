"""Windows support: same commands, Windows fixes, no Mac-only calls."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from reelkit import build, doctor, fetch, osutil

KIT = Path(__file__).resolve().parents[1]


def _fake(monkeypatch, missing=()):
    monkeypatch.setattr(doctor.shutil, "which", lambda n: None if n in missing else f"C:/tools/{n}.exe")
    monkeypatch.setattr(doctor, "_python_version", lambda: (3, 12))
    monkeypatch.setattr(doctor, "_runs", lambda cmd: True)


def _by_id(checks):
    return {c.id: c for c in checks}


def test_windows_doctor_uses_winget_not_brew(monkeypatch):
    _fake(monkeypatch, missing={"ffmpeg", "node", "git"})
    c = _by_id(doctor.check(root=Path.home() / "reel-kit", platform="win32"))
    assert "brew" not in c and "winget" in c
    assert "Gyan.FFmpeg" in c["ffmpeg"].fix and "OpenJS.NodeJS.LTS" in c["node"].fix and "Git.Git" in c["git"].fix
    assert not any("brew" in x.fix for x in c.values())


def test_windows_location_flags_onedrive(monkeypatch):
    _fake(monkeypatch)
    for bad in ("OneDrive/reel-kit", "OneDrive - Company/Documents/reel-kit", "Documents/reel-kit", "Desktop/reel-kit"):
        c = _by_id(doctor.check(root=Path.home() / bad, platform="win32"))["location"]
        assert not c.ok and "reel-kit" in c.fix, bad
    assert _by_id(doctor.check(root=Path.home() / "reel-kit", platform="win32"))["location"].ok


def test_ytdlp_runs_as_python_module(monkeypatch, tmp_path):
    seen = {}

    def fake_run(cmd, **kw):
        seen["cmd"] = cmd
        return subprocess.CompletedProcess(cmd, 1, "", "nope")
    monkeypatch.setattr(fetch.subprocess, "run", fake_run)
    fetch._run_ytdlp("https://example.com/v", tmp_path)
    assert seen["cmd"][:3] == [sys.executable, "-m", "yt_dlp"]


def test_render_resolves_npx_path(monkeypatch, tmp_path):
    seen = {}
    monkeypatch.setattr(build.shutil, "which", lambda n: "C:/node/npx.cmd" if n == "npx" else None)

    def fake_run(cmd, **kw):
        seen["cmd"] = cmd
        return subprocess.CompletedProcess(cmd, 1, "", "x")
    monkeypatch.setattr(build.subprocess, "run", fake_run)
    with pytest.raises(build.BuildError):
        (tmp_path / "comp").mkdir()
        build.render(tmp_path)
    assert seen["cmd"][0] == "C:/node/npx.cmd"


def test_open_only_opens_safe_files_inside_studio(studio, monkeypatch):
    opened = []
    monkeypatch.setattr(osutil, "_launch", lambda p: opened.append(p))
    ok = studio.review / "a.mp4"
    ok.write_bytes(b"x")
    osutil.open_path(ok, studio)
    assert opened == [ok.resolve()]
    bad_ext = studio.dir / "run.exe"
    bad_ext.write_bytes(b"x")
    outside = studio.root / "elsewhere.mp4"
    outside.write_bytes(b"x")
    for p in (bad_ext, outside, studio.dir / "missing.mp4"):
        with pytest.raises(osutil.OpenError):
            osutil.open_path(p, studio)
    assert len(opened) == 1


def test_launch_uses_startfile_on_windows(monkeypatch, tmp_path):
    calls = []
    monkeypatch.setattr(osutil.sys, "platform", "win32")
    monkeypatch.setattr(osutil.os, "startfile", lambda p: calls.append(p), raising=False)
    osutil._launch(tmp_path / "x.html")
    assert calls == [str(tmp_path / "x.html")]


def test_rk_launcher_runs_engine_and_keeps_lf_endings():
    bash = shutil.which("bash")  # on Windows a bare "bash" can hit WSL's System32 stub, not Git Bash
    r = subprocess.run([bash, str(KIT / "rk"), "doctor", "--json"], capture_output=True, text=True, timeout=300)
    assert r.returncode in (0, 1), r.stderr
    assert {c["id"] for c in json.loads(r.stdout)} >= {"git", "python", "ffmpeg", "location"}
    assert "rk text eol=lf" in (KIT / ".gitattributes").read_text()
