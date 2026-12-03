---
description: Make the finished MP4 for an approved script
argument-hint: <slug>
---
1. Confirm the script for `$ARGUMENTS` was approved. If not, show it and get a yes first.
2. `.venv/bin/python -m reelkit reel $ARGUMENTS` (if it fails, fix the cause and re-run with `--from <step>`).
3. Look at `my-studio/scripts/$ARGUMENTS/qc.jpg` against the script yourself. Fix the spec and re-run from `prep` if a clip is wrong, text sits in a red zone, or the ending isn't their end shot.
4. Open the reel for them: `open my-studio/renders/review/$ARGUMENTS.mp4`, and show `caption.txt`.
5. On their OK: `.venv/bin/python -m reelkit approve $ARGUMENTS` and tell them where the file is, ready to upload.
