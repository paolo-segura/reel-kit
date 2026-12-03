"""A tiny but complete reel folder: inbox clips, reel.json, vo.mp3 + vo.json alignment."""
import json

from tests.fixtures.make_media import clip, tone

TEXT = "Hello there world. Kumusta ka na? Tikman mo muna."


def make_reel(studio, slug="t1", **over):
    clip(studio.inbox / "a.mp4", seconds=6, audio=False)
    clip(studio.inbox / "b.mp4", seconds=6, audio=False)
    d = studio.scripts / slug
    d.mkdir(parents=True, exist_ok=True)
    step = 0.07
    (d / "vo.json").write_text(json.dumps({"chars": list(TEXT), "starts": [i * step for i in range(len(TEXT))],
                                           "ends": [i * step + step for i in range(len(TEXT))]}))
    tone(d / "vo.mp3", seconds=len(TEXT) * step)
    (d / "script.txt").write_text(TEXT)
    spec = {"slug": slug, "title": "Test", "hook": {"html": "Hello!", "until": "Kumusta"},
            "scenes": [{"id": "a", "at": 0, "clip": "a.mp4"}, {"id": "b", "at": "Kumusta", "clip": "b.mp4"}],
            "cards": [{"id": "c1", "from": "Tikman", "to": "END", "html": "<b>Taste first</b>"}],
            "sources": [{"id": "s1", "from": "Kumusta", "to": "Tikman", "text": "Source: test"}],
            "mute_captions": [["Tikman", "END"]], "end_pad": 0.5}
    spec.update(over)
    (d / "reel.json").write_text(json.dumps(spec))
    return d
