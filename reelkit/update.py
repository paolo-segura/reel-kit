"""Get the latest kit (rules, engine) without touching the user's my-studio/.

    python -m reelkit update
"""
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from reelkit.studio import KIT_ROOT


@dataclass
class UpdateResult:
    ok: bool
    message: str
    changed_files: list[str] = field(default_factory=list)


def _git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)


def update(root: Path | None = None) -> UpdateResult:
    root = Path(root or KIT_ROOT)
    dirty = [l[3:] for l in _git(root, "status", "--porcelain", "--untracked-files=no").stdout.splitlines() if l.strip()]
    if dirty:
        return UpdateResult(False, "These kit files were edited on this laptop, so I won't overwrite them: "
                                   + ", ".join(dirty) + ". Put personal changes in my-studio/preferences.md instead, "
                                   "then I can undo the edits and update.")
    before = _git(root, "rev-parse", "HEAD").stdout.strip()
    pull = _git(root, "pull", "--ff-only", "-q")
    if pull.returncode:
        return UpdateResult(False, "Update failed: " + (pull.stderr or pull.stdout).strip()[-300:])
    after = _git(root, "rev-parse", "HEAD").stdout.strip()
    if before == after:
        return UpdateResult(True, "Already up to date.")
    changed = _git(root, "diff", "--name-only", before, after).stdout.split()
    return UpdateResult(True, f"Updated: {len(changed)} file(s) changed.", changed)


def main(argv: list[str]) -> int:
    r = update()
    print(r.message)
    for f in r.changed_files:
        print("  ", f)
    return 0 if r.ok else 1
