from PIL import Image

from reelkit import fetch, frames
from tests.fixtures.make_media import clip


def test_fetch_local_file_copies_and_slugs(studio, tmp_path):
    src = clip(tmp_path / "My Reel ñ 🍵.mp4", seconds=1)
    r = fetch.fetch(str(src), studio)
    assert r.ok and not r.needs_file
    assert r.video == studio.references / r.slug / "source.mp4" and r.video.exists()
    assert r.slug.isascii() and " " not in r.slug


def test_fetch_ytdlp_failure_sets_needs_file(studio, monkeypatch):
    monkeypatch.setattr(fetch, "_run_ytdlp", lambda url, out_dir: (False, "ERROR: Instagram login required"))
    r = fetch.fetch("https://www.instagram.com/reel/ABC123/", studio)
    assert not r.ok and r.needs_file and r.video is None
    assert "screen-record" in r.message and "Traceback" not in r.message


def test_slug_handles_unicode_url():
    s = fetch.slugify("https://www.youtube.com/shorts/Xy-9_ñandú?si=1")
    assert s.isascii() and s and len(s) <= 48


def test_fetch_same_url_same_slug():
    assert fetch.url_slug("https://youtu.be/abc") == fetch.url_slug("https://youtu.be/abc")


def test_contact_sheet_tiles(tmp_path):
    v = clip(tmp_path / "v.mp4", seconds=2)
    out = frames.contact_sheet(v, tmp_path / "sheet.jpg")
    im = Image.open(out)
    assert im.size == (270 * 2, 480)  # 0 s and 1 s fit inside a 2 s clip
