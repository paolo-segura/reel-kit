"""Word timings from the ElevenLabs alignment, shifted by OFFSET into output time. Scenes anchor to phrases."""
from difflib import SequenceMatcher

OFFSET = 0.12


class PhraseNotFound(ValueError):
    def __init__(self, phrase: str, nearest: str):
        self.phrase, self.nearest = phrase, nearest
        super().__init__(f"Phrase not in the voiceover: {phrase!r}. Closest match: {nearest!r}")


class Timing:
    def __init__(self, alignment: dict, offset: float = OFFSET):
        self.al, self.offset = alignment, offset
        self.TEXT = "".join(alignment["chars"])

    def out(self, t: float) -> float:
        return round(t + self.offset, 3)

    def nearest(self, phrase: str) -> str:
        best, best_r = "", 0.0
        for size in range(max(1, len(phrase) - 3), len(phrase) + 4):
            for i in range(0, max(1, len(self.TEXT) - size + 1)):
                cand = self.TEXT[i:i + size]
                r = SequenceMatcher(None, phrase.lower(), cand.lower()).ratio()
                if r > best_r:
                    best, best_r = cand, r
        return best.strip()

    def find(self, phrase: str, after: str | int = 0) -> int:
        start = after if isinstance(after, int) else self.find(after) + len(after)
        i = self.TEXT.find(phrase, start)
        if i < 0:
            raise PhraseNotFound(phrase, self.nearest(phrase))
        return i

    def w(self, phrase: str, after: str | int = 0) -> float:
        return self.out(self.al["starts"][self.find(phrase, after)])

    def e(self, phrase: str) -> float:
        i = self.TEXT.rfind(phrase)
        if i < 0:
            raise PhraseNotFound(phrase, self.nearest(phrase))
        return self.out(self.al["ends"][i + len(phrase) - 1])

    def end(self, pad: float = 1.0) -> float:
        return round(self.out(self.al["ends"][-1]) + pad, 2)

    def words(self) -> list[tuple[str, float, float]]:
        out, cur, st, last = [], "", None, None
        for ch, s, en in zip(self.al["chars"], self.al["starts"], self.al["ends"]):
            if ch.isspace():
                if cur:
                    out.append((cur, st, last))
                cur, st = "", None
                continue
            if st is None:
                st = s
            cur += ch
            last = en
        if cur:
            out.append((cur, st, last))
        return [(wd, self.out(s), self.out(en)) for wd, s, en in out]
