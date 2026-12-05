"""Turn a reel folder (reel.json + vo.json + inbox clips) into a HyperFrames composition, then render it.

Look (default "Mino" cut): hard cuts, B-roll at 72%, hook card readable from frame 0, 2–3-word captions at y≈1023,
cards appear on their word and leave on their end phrase. Renders run one at a time.
"""
import json
import re
import shutil
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path

from reelkit import spec as specmod
from reelkit.broll import SDR_VF
from reelkit.captions import chunks
from reelkit.media import ffmpeg, probe
from reelkit.studio import Studio
from reelkit.timing import Timing

ASSETS = Path(__file__).resolve().parent / "assets"
GSAP = "https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"
FRAME = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p"


class BuildError(RuntimeError):
    pass


FONT_EXT = {".ttf", ".otf", ".woff", ".woff2"}
# A look may restyle text (font, colour, size, background) but never move it: positions keep text out of IG's red zones.
LAYOUT = re.compile(r"(?<![\w-])(top|left|right|bottom|inset|position|transform|translate|width|max-width|min-width|"
                    r"height|max-height|min-height|margin(?:-[a-z]+)?)\s*:", re.I)


def look_css(studio: Studio) -> str:
    """The user's own look, layered after the default. Raises if it tries to move text."""
    if not studio.look_css.exists():
        return ""
    css = studio.look_css.read_text()
    bad = LAYOUT.search(re.sub(r"/\*.*?\*/", "", css, flags=re.S))
    if bad:
        raise BuildError(f"Your look ({studio.look_css.relative_to(studio.root)}) sets `{bad.group(1)}`, which changes the "
                         "position or size of a text box. A look can change fonts, colours, text size and backgrounds, "
                         "not where text sits: that is what keeps it clear of Instagram's buttons. Remove that line.")
    return "\n/* your look */\n" + css


@dataclass
class BuildInfo:
    duration: float
    hook_end: float
    cues: list
    captions: list


def _load(reel_dir: Path):
    sp = specmod.load(reel_dir / "reel.json")
    vo = reel_dir / "vo.json"
    if not vo.exists():
        raise BuildError(f"No voiceover timings yet ({vo.name}). Make the voiceover first.")
    return sp, Timing(json.loads(vo.read_text()))


def _is_hdr(path: Path) -> bool:
    v = next((s for s in probe(path)["streams"] if s["codec_type"] == "video"), {})
    trc = v.get("color_transfer", "") or ""
    return "arib" in trc or "2084" in trc


def prep(reel_dir: Path, studio: Studio) -> None:
    reel_dir = Path(reel_dir)
    sp, tm = _load(reel_dir)
    for s in sp.scenes:
        if not (studio.inbox / s["clip"]).exists():
            raise BuildError(f"Clip not found in your B-roll inbox: {s['clip']}")
    prof = studio.profile()
    scenes = specmod.fill_short(specmod.resolve(sp, tm, studio), studio, prof.end_tags if prof else [])
    comp = reel_dir / "comp"
    media = comp / "media"
    if media.exists():
        shutil.rmtree(media)
    media.mkdir(parents=True)
    for sc in scenes:
        vf = (SDR_VF.rsplit(",format=", 1)[0] + "," + FRAME) if _is_hdr(sc.clip) else FRAME
        ffmpeg("-ss", f"{sc.in_point:.3f}", "-t", f"{sc.end - sc.start + 0.25:.3f}", "-i", sc.clip, "-an", "-map_metadata", "-1",
               "-vf", vf, "-c:v", "libx264", "-crf", "16", "-g", "15",
               "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", media / f"{sc.id}.mp4")
    (comp / "fonts").mkdir(exist_ok=True)
    shutil.copy(ASSETS / "fonts/TikTokSans.ttf", comp / "fonts/TikTokSans.ttf")
    if (studio.look_dir / "fonts").is_dir():
        for f in (studio.look_dir / "fonts").iterdir():
            if f.suffix.lower() in FONT_EXT:
                shutil.copy(f, comp / "fonts" / f.name)
    (comp / "scenes.json").write_text(json.dumps([[sc.id, sc.start, sc.end, str(sc.clip), sc.in_point, sc.look] for sc in scenes]))


def build(reel_dir: Path, studio: Studio) -> BuildInfo:
    reel_dir = Path(reel_dir)
    sp, tm = _load(reel_dir)
    look = look_css(studio)
    comp = reel_dir / "comp"
    if not (comp / "scenes.json").exists():
        raise BuildError("Run prep first.")
    scenes = [specmod.Scene(i, st, en, Path(c), ip, lk) for i, st, en, c, ip, lk in json.loads((comp / "scenes.json").read_text())]
    total = tm.end(sp.end_pad)

    def at(p):
        return specmod.at(p, tm, total)

    foot, tops, js, cues = [], [], [], []
    track = iter(range(10, 999))

    def layer(cid, st, en, inner, cls, style=""):
        st_attr = f' style="{style}"' if style else ""
        tops.append(f'<div class="{cls}" id="{cid}"{st_attr} data-start="{st:.3f}" data-duration="{en - st:.3f}" '
                    f'data-track-index="{next(track)}">{inner}</div>')
        if st > 0:  # the runtime doesn't hide a layer early; without this a card shows from frame 0
            js.append(f'tl.set("#{cid}", {{autoAlpha:0}}, 0); tl.set("#{cid}", {{autoAlpha:1}}, {st:.3f});')
        js.append(f'tl.set("#{cid}", {{autoAlpha:0}}, {en:.3f});')

    for i, sc in enumerate(scenes, 1):
        cls = {"raw": "shot raw", "dim": "shot dim"}.get(sc.look, "shot")
        foot.append(f'<div class="{cls}" id="w_{sc.id}" style="z-index:{i}"><video id="v_{sc.id}" src="media/{sc.id}.mp4" muted '
                    f'playsinline data-start="{sc.start:.3f}" data-duration="{sc.end - sc.start:.3f}" data-track-index="{i % 2}"></video></div>')
    hook_end = at(sp.hook["until"])
    layer("hk", 0, hook_end, sp.hook["html"], "hook", f"top:{sp.hook_top}px" if sp.hook_top else "")
    for c in sp.chips:
        layer(c["id"], at(c["from"]), at(c["to"]), c["text"], "chip")
    for c in sp.cards:
        layer(c["id"], at(c["from"]), at(c["to"]), c["html"], "card")
        cues.append((round(at(c["from"]), 3), "tick", .25))
    for c in sp.sources:
        layer(c["id"], at(c["from"]), at(c["to"]), c["text"], "src")
    mute = [(at(a), at(b)) for a, b in sp.mute_captions]
    caps = chunks(tm.words(), hook_end, sp.display)
    shown = []
    for k, (text, st) in enumerate(caps):
        en = caps[k + 1][1] if k + 1 < len(caps) else total - .3
        if not any(a - .01 <= st < b for a, b in mute):
            layer(f"cap{k}", st, en, text, "cap")
            shown.append((text, st))
    comp_id = re.sub(r"[^a-z0-9-]", "-", sp.slug.lower())
    html = f"""<!doctype html>
<html><head><meta charset="utf-8"><title>{sp.title}</title><style>{(ASSETS / "style.css").read_text()}{look}</style></head>
<body>
<div id="root" data-composition-id="{comp_id}" data-start="0" data-duration="{total}" data-width="1080" data-height="1920">
{chr(10).join(foot)}
{chr(10).join(tops)}
<script src="{GSAP}"></script>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines["{comp_id}"] = tl;
</script>
</div>
</body></html>
"""
    ids = re.findall(r'id="([^"]+)"', html)
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        raise BuildError(f"duplicate ids in reel.json: {sorted(dup)}")
    (comp / "index.html").write_text(html)
    info = BuildInfo(total, hook_end, sorted(cues), shown)
    (comp / "cues.json").write_text(json.dumps(asdict(info), indent=1, ensure_ascii=False))
    return info


def render(reel_dir: Path) -> Path:
    comp = Path(reel_dir) / "comp"
    (comp / "out").mkdir(exist_ok=True)
    out = comp / "out/final.mp4"
    r = subprocess.run([shutil.which("npx") or "npx", "--yes", "hyperframes", "render", ".", "-o", "out/final.mp4", "--sdr"],
                       cwd=comp, capture_output=True, text=True)
    if r.returncode or not out.exists():
        tail = "\n".join((r.stdout + r.stderr).splitlines()[-20:])
        raise BuildError(f"HyperFrames render failed:\n{tail}")
    return out
