"""On-screen captions: 2–3 words at a time from the VO's own timings, never ending on a weak word."""
import re

WEAK = {"a", "an", "the", "to", "my", "and", "of", "for", "in", "on", "at", "your", "is", "or", "with", "other", "every",
        "so", "i", "ang", "sa", "ng", "na", "ko", "para", "lang", "si", "ni", "mga", "ay", "at", "kung", "pero", "kasi",
        "yung", "'yung", "nang", "ka", "mo"}
COST = {1: 6, 2: 1, 3: 0, 4: 3}


def _weak(wd: str) -> bool:
    return wd.strip(".,?!:'\"").lower() in WEAK


def chunks(ws: list[tuple[str, float, float]], start_at: float, display: dict | None = None) -> list[tuple[str, float]]:
    """Split at punctuation, then pick each phrase's partition (DP): 3 words cost 0, 2 → 1, 4 → 3, 1 → 6,
    a piece ending on a weak word (except the phrase's last) +10."""
    display = display or {}
    ws = [x for x in ws if x[1] >= start_at - .05]
    phrases, cur = [], []
    for x in ws:
        cur.append(x)
        if re.search(r"[.?!:,\"]$", x[0]):
            phrases.append(cur)
            cur = []
    if cur:
        phrases.append(cur)
    out = []
    for ph in phrases:
        n = len(ph)
        best = {0: (0, [])}
        for i in range(1, n + 1):
            opts = [(best[i - k][0] + COST[k] + (10 if _weak(ph[i - 1][0]) and i < n else 0), best[i - k][1] + [(i - k, i)])
                    for k in COST if i - k in best]
            best[i] = min(opts)
        for j, i in ([(0, n)] if n <= 3 else best[n][1]):
            text = " ".join(g[0] for g in ph[j:i]).strip('"')
            for a, b in display.items():
                text = text.replace(a, b)
            out.append((text.rstrip(",:"), ph[j][1]))
    return out
