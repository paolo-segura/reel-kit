from reelkit.captions import WEAK, chunks


def ws(text, step=0.4):
    return [(w, i * step, i * step + step) for i, w in enumerate(text.split())]


def last_word(caption):
    return caption.split()[-1].strip(".,?!:'\"").lower()


def test_chunks_never_end_on_weak_word():
    for text in ("I want to go to the store now please and buy some water for my family today.",
                 "Ito ang tubig na iniinom ko araw araw para sa pamilya ko ngayon."):
        caps = chunks(ws(text), 0)
        assert all(1 <= len(c.split()) <= 4 for c, _ in caps)
        assert all(last_word(c) not in WEAK for c, _ in caps[:-1]), caps


def test_chunks_start_after_hook():
    caps = chunks(ws("one two three four five six"), 1.0)
    assert caps[0][1] >= 0.95 and "one" not in caps[0][0]


def test_display_map_applies():
    caps = chunks(ws("Ito ang K-Eight ko."), 0, {"K-Eight": "K8"})
    assert any("K8" in c for c, _ in caps) and not any("K-Eight" in c for c, _ in caps)
