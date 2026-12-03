"""The user's cloned voice via ElevenLabs: voiceover with character timings, cached; key/voice checks; instant clone.

    python -m reelkit voice check | test | key (stdin) | use <voice_id> | say <text-file> <out-stem> | clone <name> <files...>
"""
import base64
import hashlib
import json
import re
import sys
from pathlib import Path

from reelkit.studio import Studio, masked

MODEL, STABILITY, SIMILARITY = "eleven_v4", 0.45, 0.8
SAMPLE = {
    "tagalog": "Uy, kumusta? Ito 'yung boses ko, para sa mga reels ko. Sana natural pakinggan.",
    "english": "Hey, how are you? This is my voice for my reels. I hope it sounds just like me.",
}


class VoiceError(RuntimeError):
    pass


def _client(key: str):
    from elevenlabs import ElevenLabs
    return ElevenLabs(api_key=key)


def _key(studio: Studio) -> str:
    key = studio.env("ELEVENLABS_API_KEY")
    if not key:
        raise VoiceError("No ElevenLabs key yet. Run the setup step that adds it to my-studio/.env.")
    return key


def _safe(e: Exception, key: str) -> VoiceError:
    return VoiceError(f"ElevenLabs request failed: {type(e).__name__}: {str(e).replace(key, masked(key))[:300]}")


def respell_text(text: str, respell: dict[str, str] | None) -> tuple[str, list[tuple[int, int, int, int]]]:
    """Spoken text + spans (orig_start, orig_end, spoken_start, spoken_end) for each replaced whole word."""
    if not respell:
        return text, []
    rx = re.compile(r"(?<!\w)(" + "|".join(re.escape(k) for k in sorted(respell, key=len, reverse=True)) + r")(?!\w)")
    out, spans, pos, shift = [], [], 0, 0
    for m in rx.finditer(text):
        rep = respell[m.group(1)]
        out.append(text[pos:m.start()])
        s = m.start() + shift
        spans.append((m.start(), m.end(), s, s + len(rep)))
        out.append(rep)
        shift += len(rep) - (m.end() - m.start())
        pos = m.end()
    out.append(text[pos:])
    return "".join(out), spans


def realign(text: str, spoken_al: dict, spans) -> dict:
    """Map the spoken alignment back onto the original text, so captions show the real spelling."""
    starts, ends = spoken_al["starts"], spoken_al["ends"]
    o_starts, o_ends, i, j = [], [], 0, 0
    for os_, oe, ss, se in spans + [(len(text), len(text), None, None)]:
        while i < os_:
            o_starts.append(starts[j]); o_ends.append(ends[j]); i += 1; j += 1
        if ss is None:
            break
        n, m = oe - os_, se - ss
        for k in range(n):
            a, b = ss + k * m // n, ss + max((k + 1) * m // n, k * m // n + 1) - 1
            o_starts.append(starts[a]); o_ends.append(ends[min(b, se - 1)])
        i, j = oe, se
    return {"chars": list(text), "starts": o_starts, "ends": o_ends}


def voiceover(text: str, out_stem: Path, studio: Studio, respell: dict[str, str] | None = None) -> tuple[Path, dict]:
    key = _key(studio)
    voice_id = studio.env("ELEVENLABS_VOICE_ID")
    if not voice_id:
        raise VoiceError("No voice yet. Finish the voice clone step so my-studio/.env has ELEVENLABS_VOICE_ID.")
    spoken, spans = respell_text(text, respell)
    studio.cache.mkdir(parents=True, exist_ok=True)
    h = hashlib.sha1(json.dumps([spoken, voice_id, MODEL, STABILITY, SIMILARITY]).encode()).hexdigest()[:16]
    mp3_c, js_c = studio.cache / f"vo-{h}.mp3", studio.cache / f"vo-{h}.json"
    if not mp3_c.exists():
        from elevenlabs import VoiceSettings
        try:
            r = _client(key).text_to_speech.convert_with_timestamps(
                voice_id=voice_id, text=spoken, model_id=MODEL,
                voice_settings=VoiceSettings(stability=STABILITY, similarity_boost=SIMILARITY))
        except Exception as e:
            raise _safe(e, key) from None
        a = r.alignment
        js_c.write_text(json.dumps({"chars": a.characters, "starts": a.character_start_times_seconds,
                                    "ends": a.character_end_times_seconds}))
        mp3_c.write_bytes(base64.b64decode(r.audio_base_64))
    al = realign(text, json.loads(js_c.read_text()), spans)
    out = Path(out_stem)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.with_suffix(".mp3").write_bytes(mp3_c.read_bytes())
    out.with_suffix(".json").write_text(json.dumps(al, ensure_ascii=False))
    return out.with_suffix(".mp3"), al


def key_ok(studio: Studio) -> tuple[bool, str]:
    try:
        key = _key(studio)
        _client(key).user.get()
        return True, f"key {masked(key)} works"
    except VoiceError as e:
        return False, str(e)
    except Exception as e:
        return False, str(_safe(e, studio.env("ELEVENLABS_API_KEY") or ""))


def voice_ok(studio: Studio) -> tuple[bool, str]:
    vid = studio.env("ELEVENLABS_VOICE_ID")
    if not vid:
        return False, "no voice ID saved yet"
    try:
        v = _client(_key(studio)).voices.get(voice_id=vid)
        return True, f"voice '{getattr(v, 'name', vid)}' found"
    except Exception as e:
        return False, f"voice {vid} not found on this account ({type(e).__name__})"


def clone_instant(name: str, files: list[Path], studio: Studio) -> str:
    key = _key(studio)
    handles = [open(f, "rb") for f in files]
    try:
        r = _client(key).voices.ivc.create(name=name, files=handles, remove_background_noise=True)
    except Exception as e:
        raise _safe(e, key) from None
    finally:
        for h in handles:
            h.close()
    studio.set_env("ELEVENLABS_VOICE_ID", r.voice_id)
    return r.voice_id


def test_line(studio: Studio) -> Path:
    p = studio.profile()
    lang = (p.languages[0] if p and p.languages else "english").lower()
    mp3, _ = voiceover(SAMPLE.get(lang, SAMPLE["english"]), studio.vo / "test", studio, p.respell if p else None)
    return mp3


def main(argv: list[str]) -> int:
    s = Studio()
    cmd = argv[0] if argv else "check"
    if cmd == "check":
        for ok, msg in (key_ok(s), voice_ok(s)):
            print(("✅ " if ok else "❌ ") + msg)
    elif cmd == "test":
        print(test_line(s))
    elif cmd == "say":
        p = s.profile()
        print(voiceover(Path(argv[1]).read_text().strip(), Path(argv[2]), s, p.respell if p else None)[0])
    elif cmd == "key":  # key arrives on stdin so it never sits in a command line or gets printed
        key = sys.stdin.readline().strip()
        if not key:
            print("No key received.")
            return 1
        s.set_env("ELEVENLABS_API_KEY", key)
        print(f"Saved key {masked(key)} to my-studio/.env")
    elif cmd == "use":
        s.set_env("ELEVENLABS_VOICE_ID", argv[1])
        print("voice id saved:", argv[1])
    elif cmd == "clone":
        print("voice id saved:", clone_instant(argv[1], [Path(f) for f in argv[2:]], s))
    return 0
