"""Where a user's own stuff lives: my-studio/ (gitignored, never touched by updates)."""
import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

import yaml

KIT_ROOT = Path(__file__).resolve().parents[1]


@dataclass
class Profile:
    mode: Literal["kangen", "business"]
    name: str = ""
    languages: list[str] = field(default_factory=list)
    cta: str = ""
    respell: dict[str, str] = field(default_factory=dict)
    end_tags: list[str] = field(default_factory=list)
    banned: list[str] = field(default_factory=list)
    script_source: Literal["write", "own"] = "write"  # "own": they bring finished scripts; voice them word for word


def masked(value: str) -> str:
    """Show at most the last 4 characters of a secret."""
    return "…" + value[-4:] if value and len(value) > 8 else "…"


class Studio:
    def __init__(self, root: Path | None = None):
        self.root = Path(root or os.environ.get("REELKIT_HOME") or KIT_ROOT)
        self.dir = self.root / "my-studio"
        self.inbox = self.dir / "broll-inbox"
        self.tags_csv = self.inbox / "tags.csv"
        self.references = self.dir / "references"
        self.scripts = self.dir / "scripts"
        self.vo = self.dir / "vo"
        self.music = self.dir / "music"
        self.review = self.dir / "renders" / "review"
        self.export = self.dir / "renders" / "export"
        self.cache = self.dir / ".cache"
        self.profile_md = self.dir / "profile.md"
        self.prefs_md = self.dir / "preferences.md"
        self.checklist_json = self.dir / "checklist.json"
        self.env_path = self.dir / ".env"
        self.look_dir = self.dir / "look"  # optional brand look: look.css + fonts/
        self.look_css = self.look_dir / "look.css"

    def ensure(self) -> None:
        for d in (self.inbox, self.references, self.scripts, self.vo, self.music, self.review, self.export, self.cache):
            d.mkdir(parents=True, exist_ok=True)

    def _env_lines(self) -> list[str]:
        return self.env_path.read_text().splitlines() if self.env_path.exists() else []

    def env(self, key: str) -> str | None:
        for line in self._env_lines():
            k, sep, v = line.partition("=")
            if sep and k.strip() == key:
                return v.strip().strip('"').strip("'") or None
        return None

    def set_env(self, key: str, value: str) -> None:
        lines = [l for l in self._env_lines() if l.partition("=")[0].strip() != key]
        lines.append(f"{key}={value}")
        self.dir.mkdir(parents=True, exist_ok=True)
        fd = os.open(self.env_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as f:
            f.write("\n".join(lines) + "\n")
        os.chmod(self.env_path, 0o600)

    def profile(self) -> Profile | None:
        if not self.profile_md.exists():
            return None
        m = re.search(r"```ya?ml\n(.*?)```", self.profile_md.read_text(), re.S)
        if not m:
            return None
        data = yaml.safe_load(m.group(1)) or {}
        known = {k: data[k] for k in Profile.__dataclass_fields__ if k in data}
        return Profile(**known)
