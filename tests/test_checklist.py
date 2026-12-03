import json

import pytest

from reelkit import checklist


def probes(ok=True):
    return {i: (lambda s, ok=ok: (ok, "detail")) for i, _, kind, _ in checklist.ITEMS if kind == "auto"}


def test_items_are_twelve_with_say_lines():
    assert len(checklist.ITEMS) == 12
    assert all(say for *_, say in checklist.ITEMS)


def test_tick_rejects_auto_item(studio):
    with pytest.raises(ValueError):
        checklist.tick(studio, "eleven_key")


def test_tick_manual_persists(studio):
    checklist.tick(studio, "mic")
    assert json.loads(studio.checklist_json.read_text())["mic"] is True
    st = {x.id: x for x in checklist.status(studio, probes(False))}
    assert st["mic"].done and not st["eleven_key"].done


def test_status_counts(studio):
    checklist.tick(studio, "mic")
    st = checklist.status(studio, probes(True))
    assert sum(x.done for x in st) == 9  # 8 auto + mic


def test_html_contains_say_for_open_items_only(studio):
    checklist.tick(studio, "mic")
    html = checklist.write_html(studio, probes(False)).read_text()
    say = dict((i, s) for i, _, _, s in checklist.ITEMS)
    assert say["eleven_key"] in html and say["mic"] not in html
    assert "1 of 12 done" in html


def test_html_has_no_key_material(studio):
    key = "sk_" + "f00d" * 10
    studio.set_env("ELEVENLABS_API_KEY", key)
    html = checklist.write_html(studio, probes(True)).read_text()
    assert key not in html and key[-8:] not in html


def test_real_probes_offline(studio, monkeypatch):
    """No network in tests: key/voice probes are stubbed, the rest read the studio."""
    monkeypatch.setattr(checklist.voice, "key_ok", lambda s: (False, "no key"))
    monkeypatch.setattr(checklist.voice, "voice_ok", lambda s: (False, "no voice"))
    monkeypatch.setattr(checklist.doctor, "check", lambda root=None: [])
    st = {x.id: x for x in checklist.status(studio)}
    assert not st["profile"].done and not st["first_reel"].done and st["inbox_clips"].detail.startswith("0 of 20")
