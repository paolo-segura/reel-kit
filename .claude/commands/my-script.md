---
description: Turn your own finished script into a reel, word for word (no rewriting)
argument-hint: <paste your script, or a file path>
---
The user wrote this script themselves. Your job is the edit, not the writing.

1. Take the script from `$ARGUMENTS` (pasted text, or a `.txt`/`.docx`/`.md` file they point to). If there's nothing, ask them to paste it.
2. **Never change their words.** Separate only what isn't spoken: stage directions, `[B-roll: …]` notes, scene labels, emoji. Keep their B-roll notes; they tell you which clip goes where. If you're unsure whether a line is meant to be spoken, ask.
3. Check the spoken words against the profile's `banned` list (and `rules/kangen/` in Kangen mode). If a line breaks one, quote it, say why in one sentence, and ask what they want to do. Don't fix it for them, and don't block the rest.
4. Show the exact words that will be voiced, plus the hook you'll put on screen (their first line, shortened only if it won't fit in 2–3 lines). Get a yes.
5. On a yes: pick a slug, save `my-studio/scripts/<slug>/script.txt` (spoken words exactly as approved) and write `reel.json` (see CLAUDE.md). Use their B-roll notes first, then `broll` tags; one scene per line; end on an `end-shot` clip. Ask if they want a post caption drafted; write `caption.txt` only if yes.
6. Run `/reel <slug>`.
