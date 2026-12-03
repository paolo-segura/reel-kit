---
description: Get the latest Reel Kit (never touches your studio)
---
Run `.venv/bin/python -m reelkit update`. If it refuses because kit files were edited, explain that personal changes belong in `my-studio/preferences.md`, offer to move their edits there, then `git checkout -- <files>` after a yes and update again. Afterwards, if `requirements.txt` is among the changed files, show what changed in it and ask; only after a yes run `.venv/bin/pip install -q -r requirements.txt`. Then re-read `CLAUDE.md` and `rules/`.
