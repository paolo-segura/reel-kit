---
description: Write a reel script + edit plan in your voice
argument-hint: <idea, or "from the last breakdown">
---
1. Write the script following `rules/core/script-formula.md` in the user's voice (profile + preferences), from their own story. Use the breakdown's idea and structure, never its wording.
2. Run the hook check (`rules/core/hooks.md`) and show the card with 2–3 alternative hooks.
3. Tagalog/Taglish: run the grammar pass. Kangen: check every line against `rules/kangen/`.
4. Show the script for approval. Revise until they say yes.
5. On a yes: pick a slug, save `my-studio/scripts/<slug>/script.txt` (exact spoken words, no stage directions) and write `reel.json` (see CLAUDE.md), with clips chosen from `broll` by tag, one scene per line, ending on an `end-shot` clip. Also draft the post caption per `rules/core/post-captions.md` into `caption.txt`.
6. Ask if they want the reel made now (`/reel <slug>`).
