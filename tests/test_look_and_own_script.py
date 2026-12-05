"""Own brand look (my-studio/look/) and "I bring my own scripts" (profile script_source)."""
import pytest

from reelkit import build, pipeline
from tests.reel_fixture import make_reel


def _look(studio, css):
    (studio.look_dir / "fonts").mkdir(parents=True, exist_ok=True)
    (studio.look_dir / "look.css").write_text(css)


def test_look_css_layers_after_default_and_fonts_copied(studio):
    d = make_reel(studio)
    _look(studio, '@font-face { font-family:"Brand"; src:url("fonts/Brand.ttf"); }\n.cap { font-family:"Brand"; color:#7fd3c4; }')
    (studio.look_dir / "fonts/Brand.ttf").write_bytes(b"font")
    build.prep(d, studio)
    build.build(d, studio)
    html = (d / "comp/index.html").read_text()
    assert html.index(".cap { font-family:\"Brand\"") > html.index("TikTokSans.ttf")  # theirs wins the cascade
    assert (d / "comp/fonts/Brand.ttf").read_bytes() == b"font"
    assert (d / "comp/fonts/TikTokSans.ttf").exists()


def test_no_look_keeps_default(studio):
    d = make_reel(studio)
    build.prep(d, studio)
    build.build(d, studio)
    assert "/* your look */" not in (d / "comp/index.html").read_text()


@pytest.mark.parametrize("prop", ["top:10px", "left: 0", "right:0", "bottom:0", "inset:0", "position:fixed",
                                  "transform:none", "width:900px", "max-width:1000px", "margin-top:-200px"])
def test_look_cannot_move_text_into_red_zones(studio, prop):
    d = make_reel(studio)
    _look(studio, f".cap {{ {prop}; }}")
    build.prep(d, studio)
    with pytest.raises(build.BuildError, match="position"):
        build.build(d, studio)


def test_look_allows_font_colour_size_and_background(studio):
    d = make_reel(studio)
    _look(studio, ".hook { font-size:76px; letter-spacing:0; color:#fff; } .card { background:#0e1a2b; color:#f3e9d2; border-radius:4px; }")
    build.prep(d, studio)
    build.build(d, studio)


def test_changing_look_triggers_rebuild(studio):
    d = make_reel(studio)
    before = pipeline.inputs_sig(d, studio)
    _look(studio, ".cap { color:#ff0; }")
    assert pipeline.inputs_sig(d, studio) != before


def test_profile_script_source_defaults_to_write(studio):
    studio.profile_md.write_text("```yaml\nmode: business\nname: A\n```\n")
    assert studio.profile().script_source == "write"
    studio.profile_md.write_text("```yaml\nmode: business\nname: A\nscript_source: own\n```\n")
    assert studio.profile().script_source == "own"
