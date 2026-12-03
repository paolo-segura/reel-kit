"""Final audio: the user's VO (cleaned up), a music bed ducked under the voice, card ticks; muxed onto the render.

Levels: music louder under the hook, then quiet; VO always on top. Output: renders/review/<slug>.mp4.
"""
import json
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

from reelkit import sfx
from reelkit import spec as specmod
from reelkit.media import duration
from reelkit.studio import Studio
from reelkit.timing import OFFSET

SR = 48000
ENCODE = ["-map_metadata", "-1", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
          "-af", "loudnorm=I=-15:TP=-1.5:LRA=9", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart"]


def _read(path: Path, filters: str = "") -> np.ndarray:
    cmd = ["ffmpeg", "-v", "error", "-i", str(path)] + (["-af", filters] if filters else []) + ["-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype="<f4").astype(float)


def mix(reel_dir: Path, studio: Studio, music: str | None = None) -> Path:
    reel_dir = Path(reel_dir)
    sp = specmod.load(reel_dir / "reel.json")
    music = music or sp.music
    cues = json.loads((reel_dir / "comp/cues.json").read_text())
    video = reel_dir / "comp/out/final.mp4"
    dur = duration(video)
    n = int(SR * dur)
    out = np.zeros(n + SR)
    vo = _read(reel_dir / "vo.mp3", "highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=80")
    vo /= max(np.abs(vo).max(), 1e-6)
    i = int(SR * OFFSET)
    out[i:i + len(vo)] += 0.95 * vo[: len(out) - i]
    track = studio.music / f"{music}.mp3" if music else None
    use_track = bool(track and track.exists())
    level = np.full(n, .16 if use_track else .10)
    level[: int(SR * cues["hook_end"])] = .32 if use_track else .25
    env = np.convolve(np.abs(np.pad(vo, (i, max(0, n - i - len(vo))))[:n]), np.ones(2400) / 2400, mode="same")
    duck = 1 - .55 * np.clip(env / (env.max() + 1e-9) * 3, 0, 1)
    if use_track:
        skip = max(0.0, min(12.0, duration(track) - dur - 1))
        bed = _read(track, f"atrim=start={skip:.2f},asetpts=PTS-STARTPTS,loudnorm=I=-16:TP=-1.5,"
                           f"afade=t=out:st={max(0.0, dur - 1.5):.2f}:d=1.5")[:n]
        if len(bed) < n:  # loop a short track rather than leave silence
            bed = np.resize(bed, n) if len(bed) else np.zeros(n)
    else:
        bed = sfx.music_bed(dur, bpm=104, gain=1.0)[:n]
    out[:len(bed)] += level[:len(bed)] * bed * duck[:len(bed)]
    for t, kind, g in cues["cues"]:
        s = sfx.KINDS[kind]()
        s = s / max(np.abs(s).max(), 1e-6)
        j = int(SR * t)
        out[j:j + len(s)] += .45 * g * s[: len(out) - j]
    out = out[:n]
    out *= .89 / max(np.abs(out).max(), .89)
    wav = Path(tempfile.mkdtemp()) / "audio.wav"
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(np.repeat((out * 32767).astype("<i2")[:, None], 2, axis=1).tobytes())
    studio.review.mkdir(parents=True, exist_ok=True)
    dst = studio.review / f"{reel_dir.name}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(wav), "-map", "0:v", "-map", "1:a", *ENCODE,
                    "-shortest", str(dst)], check=True)
    return dst
