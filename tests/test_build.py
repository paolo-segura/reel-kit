import re
from pathlib import Path

import pytest

from reelkit import build
from reelkit.media import probe
from tests.reel_fixture import make_reel

ZONES = [(0, 0, 1080, 290), (0, 1535, 1080, 1920), (895, 960, 1080, 1535)]


def built(studio):
    d = make_reel(studio)
    build.prep(d, studio)
    return d, build.build(d, studio)


def test_build_html_has_no_duplicate_ids(studio):
    d, info = built(studio)
    ids = re.findall(r'id="([^"]+)"', (d / "comp/index.html").read_text())
    assert ids and len(ids) == len(set(ids))
    assert (d / "comp/media/a.mp4").exists() and (d / "comp/fonts/TikTokSans.ttf").exists()


def test_cards_hidden_before_start(studio):
    d, info = built(studio)
    html = (d / "comp/index.html").read_text()
    assert 'tl.set("#c1", {autoAlpha:0}, 0);' in html
    assert info.cues and info.cues[0][1] == "tick"


def test_captions_muted_in_ranges(studio):
    d, info = built(studio)
    tikman = min(t for t, *_ in info.cues)
    assert info.captions and all(st < tikman - 0.01 for _, st in info.captions)


def test_text_outside_red_zones():
    css = (Path(build.__file__).parent / "assets/style.css").read_text()

    def px(cls, prop):
        block = re.search(r"\." + cls + r" \{(.*?)\}", css, re.S).group(1)
        m = re.search(prop + r":(\d+)px", block)
        return int(m.group(1)) if m else None

    assert px("cap", "top") >= 290 and px("cap", "top") + 64 <= 1535
    assert px("hook", "top") >= 290 and px("card", "top") >= 290 and px("chip", "top") >= 290
    assert 1080 - px("src", "right") <= 895  # source text stays left of the right-side buttons


def test_missing_clip_names_it(studio):
    d = make_reel(studio, scenes=[{"id": "a", "at": 0, "clip": "nope.mp4"}])
    with pytest.raises(build.BuildError, match="nope.mp4"):
        build.prep(d, studio)


@pytest.mark.slow
def test_render_smoke(studio):
    d, info = built(studio)
    out = build.render(d)
    v = next(s for s in probe(out)["streams"] if s["codec_type"] == "video")
    assert (v["width"], v["height"]) == (1080, 1920)
    assert abs(float(probe(out)["format"]["duration"]) - info.duration) < 0.5
