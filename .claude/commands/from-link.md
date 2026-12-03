---
description: Break down a YouTube/IG/TikTok reel and offer a script in your voice
argument-hint: <link or file>
---
For each link or file in $ARGUMENTS:
1. `.venv/bin/python -m reelkit fetch "<link>"`. If `needs_file` is true, show its message and wait for the file.
2. `.venv/bin/python -m reelkit transcribe <video>` (pass the language code if obvious, e.g. `tl` or `en`).
3. Make a contact sheet: `.venv/bin/python -c "from reelkit.frames import contact_sheet; contact_sheet('<video>', '<dir>/sheet.jpg')"` and look at it.
4. Show the **breakdown card**: Hook (first words + first shot) · Structure (beats) · Key points · Ending + CTA · **Flagged lines** (anything that breaks `rules/core/sourcing-references.md`, the profile's `banned` list or, in Kangen mode, `rules/kangen/compliance.md`).
5. Ask: "Gusto mo ba ng script na ganito, sa boses at kwento mo?" Then use `/script`.
