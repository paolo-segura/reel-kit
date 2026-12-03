"""Each user's own instrumental music library, generated with ElevenLabs Music (no licensing to sort out).

    python -m reelkit music list | make [name ...]     (make with no names = the starter set)
"""
import sys
from pathlib import Path

from reelkit.studio import Studio

LEN_MS = 80_000
BED = ("Instrumental only, no vocals. Made to sit under spoken voiceover: sparse midrange, no busy lead melody, "
       "steady energy, no big drops or long silences. Starts immediately with no fade-in. Full groove from the first second.")
BANK = {
    "lofi-morning": "Warm lo-fi hip hop, 78 BPM. Mellow Rhodes chords, dusty vinyl crackle, soft boom-bap drums, round bass. Calm sunny kitchen morning.",
    "lofi-night": "Late-night lo-fi, 70 BPM. Muted jazz guitar, tape wobble, brushed drums, deep soft bass. Quiet, intimate, reflective.",
    "indie-bedroom": "Bedroom indie pop, 104 BPM. Jangly clean electric guitar, simple live drums, warm bass, light synth pad. Moody but hopeful.",
    "indie-folk": "Indie folk, 96 BPM. Fingerpicked acoustic guitar, stomps and handclaps, soft upright bass. Sincere, homey, tender, family feeling.",
    "feelgood-pop": "Feel-good pop groove, 118 BPM. Funky muted guitar, handclaps, punchy kick, bright bass. Sunny, playful, confident.",
    "inspire-piano": "Inspirational piano and soft strings, 72 BPM. Simple repeating piano motif, gentle gradual build with light percussion. Warm, emotional, not cheesy.",
    "neo-soul": "Neo-soul R&B instrumental, 84 BPM. Lush electric piano, laid-back swung drums, smooth bass. Aesthetic, grown-up, quietly confident.",
    "house-uplift": "Melodic house, 124 BPM. Four-on-the-floor kick, warm chord stabs, rolling bass, airy filtered synth. Bright, driving, feel-good.",
    "house-deep": "Deep house, 120 BPM. Soft kick, round bassline, muted Rhodes stabs, subtle shaker. Cool, grown-up, late afternoon.",
    "indie-rock": "Indie rock, 112 BPM. Chiming clean electric guitars, driving live drums, melodic bass. Warm, nostalgic, heartfelt.",
    "alt-electro": "Alternative rock meets electronic, 124 BPM. Electric guitar riff layered with pulsing synth bass, sidechained pads and hard live drums.",
    "ambient-drive": "Ambient rock with a real groove, 92 BPM. Delay guitars and atmospheric pads over a driving drum beat and a strong melodic bass line.",
    "pop-80s-night": "Modern 80s synth-pop, 108 BPM. Gated snare, gliding analog bass, shimmering synth arpeggio, clean guitar accents. Romantic, sincere.",
    "pop-80s-sunset": "Warm 80s-inspired pop, 98 BPM. Lush analog chords, punchy gated drums, funky bass, soft guitar chops. Tender and hopeful.",
    "kpop-groove": "K-pop style instrumental, 112 BPM. Glossy synths, slap-style bass, crisp pop drums, funky guitar, clean polished production. Stylish, confident.",
    "kpop-bright": "K-pop style instrumental, 116 BPM. Glossy synths, funky guitar licks, crisp trap-pop drums, bouncy bass, clean polished production. Bright, charming.",
    "jrock-electro": "Japanese rock with electronic drums and synths, 142 BPM. Fast bright guitars, synth lead kept low, driving bass, energetic drums. Sporty, hopeful.",
    "krock-indie": "Korean indie rock instrumental, 100 BPM. Soft overdriven guitars, clean arpeggios, gentle live drums, warm bass. Bittersweet, tender, restrained.",
}
STARTER = ["indie-folk", "lofi-morning", "feelgood-pop", "inspire-piano", "pop-80s-sunset", "house-uplift"]


class MusicError(RuntimeError):
    pass


def _client(key: str):
    from elevenlabs import ElevenLabs
    return ElevenLabs(api_key=key)


def names(studio: Studio) -> list[str]:
    return sorted(p.stem for p in studio.music.glob("*.mp3"))


def generate_bank(studio: Studio, wanted: list[str] | None = None) -> list[Path]:
    key = studio.env("ELEVENLABS_API_KEY")
    if not key:
        raise MusicError("Add your ElevenLabs key first (setup step).")
    wanted = wanted or STARTER
    unknown = [n for n in wanted if n not in BANK]
    if unknown:
        raise MusicError(f"Unknown track names: {unknown}. Choose from: {', '.join(BANK)}")
    studio.music.mkdir(parents=True, exist_ok=True)
    made, c = [], _client(key)
    for name in wanted:
        p = studio.music / f"{name}.mp3"
        if p.exists():
            continue
        audio = b"".join(c.music.compose(prompt=f"{BANK[name]} {BED}", music_length_ms=LEN_MS, force_instrumental=True))
        p.write_bytes(audio)
        made.append(p)
    return made


def main(argv: list[str]) -> int:
    s = Studio()
    if argv and argv[0] == "make":
        todo = [n for n in (argv[1:] or STARTER) if not (s.music / f"{n}.mp3").exists()]
        print(f"Making {len(todo)} track(s), {LEN_MS // 1000}s each. This uses ElevenLabs music credits "
              "(check your balance at elevenlabs.io → Subscription).")
        for p in generate_bank(s, argv[1:] or None):
            print("made", p.name)
    print("Your music:", ", ".join(names(s)) or "(none yet)")
    print("Available to make:", ", ".join(n for n in BANK if n not in names(s)))
    return 0
