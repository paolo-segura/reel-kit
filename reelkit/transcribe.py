"""Words + timings of a reference video. ElevenLabs Scribe when a key exists (best for Tagalog), else local Whisper.

    python -m reelkit transcribe <video> [language]
"""
import json
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

from reelkit.media import ffmpeg
from reelkit.studio import Studio


class TranscribeError(RuntimeError):
    pass


@dataclass
class Transcript:
    text: str
    words: list[tuple[str, float, float]]
    engine: str


def _scribe(audio: Path, key: str, language: str | None):
    from elevenlabs import ElevenLabs
    with open(audio, "rb") as f:
        r = ElevenLabs(api_key=key).speech_to_text.convert(model_id="scribe_v1", file=f, language_code=language)
    words = [(w.text, float(w.start or 0), float(w.end or 0)) for w in (r.words or []) if getattr(w, "type", "word") == "word"]
    return r.text, words


def _whisper(audio: Path, language: str | None):
    from faster_whisper import WhisperModel  # optional dependency
    segs, _ = WhisperModel("small", compute_type="int8").transcribe(str(audio), language=language, word_timestamps=True)
    words, parts = [], []
    for s in segs:
        parts.append(s.text.strip())
        words += [(w.word.strip(), w.start, w.end) for w in (s.words or [])]
    return " ".join(parts), words


def transcribe(video: Path, studio: Studio, language: str | None = None) -> Transcript:
    video = Path(video)
    cache = video.parent / "transcript.json"
    if cache.exists():
        d = json.loads(cache.read_text())
        if language is None or d.get("language") == language:
            return Transcript(d["text"], [tuple(w) for w in d["words"]], d["engine"])
    audio = Path(tempfile.mkdtemp()) / "audio.mp3"
    ffmpeg("-i", video, "-vn", "-ac", "1", "-ar", "16000", "-b:a", "64k", audio)
    key = studio.env("ELEVENLABS_API_KEY")
    if key:
        text, words, engine = *_scribe(audio, key, language), "scribe"
    else:
        try:
            text, words, engine = *_whisper(audio, language), "whisper"
        except ImportError:
            raise TranscribeError("No transcriber available. Add your ElevenLabs key (setup step) "
                                  "or install the free local option: .venv/bin/pip install faster-whisper") from None
    t = Transcript(text, [tuple(w) for w in words], engine)
    cache.write_text(json.dumps({"text": t.text, "words": t.words, "engine": engine, "language": language}, ensure_ascii=False))
    (video.parent / "transcript.txt").write_text(t.text + "\n")
    return t


def main(argv: list[str]) -> int:
    t = transcribe(Path(argv[0]), Studio(), argv[1] if len(argv) > 1 else None)
    print(f"[{t.engine}] {t.text}")
    return 0
