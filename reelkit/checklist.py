"""Setup checklist: auto-checks what it can, manual items are ticked by telling Claude. Writes my-studio/checklist.html.

    python -m reelkit checklist [--open] | tick <id>
"""
import html
import json
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from reelkit import broll, doctor, music, voice
from reelkit.studio import Studio

ASSET = Path(__file__).resolve().parent / "assets/checklist.html"
INBOX_TARGET, MUSIC_TARGET = 20, 3

ITEMS = [
    ("tools", "Tools installed (ffmpeg, Node, yt-dlp…)", "auto", "Run setup and install what's missing"),
    ("location", "Kit is in ~/reel-kit (not iCloud)", "auto", "Move my Reel Kit out of iCloud"),
    ("profile", "Your profile (Kangen or your business)", "auto", "Start my interview"),
    ("claude_plan", "Claude Pro or Max plan", "manual", "I have Claude Pro"),
    ("eleven_key", "ElevenLabs account + API key", "auto", "Help me add my ElevenLabs key"),
    ("mic", "A microphone (USB or lapel)", "manual", "I have a mic"),
    ("voice_recorded", "Voice samples recorded", "manual", "Give me my voice recording script"),
    ("voice_clone", "Your voice clone exists", "auto", "Help me make my voice clone"),
    ("voice_approved", "You approved your test voiceover", "manual", "Play my test voice"),
    ("inbox_clips", f"B-roll inbox: {INBOX_TARGET}+ tagged clips", "auto", "Give me my shot list"),
    ("music", f"Music library: {MUSIC_TARGET}+ tracks", "auto", "Make my music library"),
    ("first_reel", "First reel approved", "auto", "Make a reel from this link: <paste link>"),
]
IDS = {i: kind for i, _, kind, _ in ITEMS}


@dataclass
class ItemStatus:
    id: str
    label: str
    done: bool
    detail: str
    say: str


def _manual(studio: Studio) -> dict:
    return json.loads(studio.checklist_json.read_text()) if studio.checklist_json.exists() else {}


def tick(studio: Studio, item: str, done: bool = True) -> None:
    if IDS.get(item) != "manual":
        raise ValueError(f"{item!r} is checked automatically; only {[i for i, k in IDS.items() if k == 'manual']} can be ticked")
    m = _manual(studio)
    m[item] = done
    studio.dir.mkdir(parents=True, exist_ok=True)
    studio.checklist_json.write_text(json.dumps(m, indent=1))


def default_probes() -> dict:
    cache = {}

    def checks():
        if "doctor" not in cache:
            cache["doctor"] = doctor.check()
        return cache["doctor"]

    def tools(s):
        bad = [c.id for c in checks() if not c.ok and c.id != "location"]
        return not bad, "all set" if not bad else "missing: " + ", ".join(bad)

    def location(s):
        c = next((c for c in checks() if c.id == "location"), None)
        return (c.ok, c.detail) if c else (True, "")

    def inbox(s):
        clips = [c for c in broll.index(s) if not c.missing]
        tagged = sum(1 for c in clips if c.tags)
        return tagged >= INBOX_TARGET, f"{tagged} of {INBOX_TARGET} tagged ({len(clips)} clips in the inbox)"

    def tracks(s):
        n = len(music.names(s))
        return n >= MUSIC_TARGET, f"{n} of {MUSIC_TARGET} tracks"

    def first(s):
        n = len(list(s.export.glob("*.mp4")))
        return n > 0, f"{n} reel(s) approved"

    return {"tools": tools, "location": location,
            "profile": lambda s: (s.profile() is not None, "Kangen" if (p := s.profile()) and p.mode == "kangen" else
                                  "your business" if p else "not yet"),
            "eleven_key": voice.key_ok, "voice_clone": voice.voice_ok,
            "inbox_clips": inbox, "music": tracks, "first_reel": first}


def status(studio: Studio, probes: dict | None = None) -> list[ItemStatus]:
    probes = probes or default_probes()
    manual = _manual(studio)
    out = []
    for i, label, kind, say in ITEMS:
        if kind == "manual":
            done, detail = bool(manual.get(i)), ""
        else:
            try:
                done, detail = probes[i](studio)
            except Exception as e:  # a probe must never break the page
                done, detail = False, f"couldn't check ({type(e).__name__})"
        out.append(ItemStatus(i, label, done, detail, say))
    return out


def write_html(studio: Studio, probes: dict | None = None, statuses: list[ItemStatus] | None = None) -> Path:
    st = statuses if statuses is not None else status(studio, probes)
    rows = []
    for x in st:
        say = "" if x.done else f'<div class="say">Say: <code>{html.escape(x.say)}</code></div>'
        detail = f'<div class="detail">{html.escape(x.detail)}</div>' if x.detail else ""
        rows.append(f'<li class="{"done" if x.done else "todo"}"><span class="mark">{"✅" if x.done else "⬜"}</span>'
                    f'<span class="label">{html.escape(x.label)}</span>{detail}{say}</li>')
    done = sum(x.done for x in st)
    page = (ASSET.read_text().replace("{{ITEMS}}", "\n".join(rows)).replace("{{DONE}}", str(done))
            .replace("{{TOTAL}}", str(len(st))).replace("{{PCT}}", str(round(100 * done / len(st))))
            .replace("{{WHEN}}", datetime.now().strftime("%b %d, %I:%M %p")))
    studio.dir.mkdir(parents=True, exist_ok=True)
    out = studio.dir / "checklist.html"
    out.write_text(page)
    return out


def main(argv: list[str]) -> int:
    s = Studio()
    if argv and argv[0] == "tick":
        tick(s, argv[1])
    st = status(s)
    out = write_html(s, statuses=st)
    for x in st:
        print(("✅ " if x.done else "⬜ ") + x.label + (f" — {x.detail}" if x.detail else ""))
    if "--open" in argv and sys.platform == "darwin":
        subprocess.run(["open", str(out)])
    print(out)
    return 0
