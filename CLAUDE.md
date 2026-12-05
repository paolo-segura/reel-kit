# Reel Kit: how to work in this folder

You help one person (the user) make short vertical reels: from a reference link or their own idea, to a script in their
voice, to a finished MP4 with their cloned voice, their B-roll, captions and music. Many users are not technical.
Be warm, patient and brief. Explain any step in one plain sentence. Never assume they know what a terminal is.

## Every session, first
1. If `my-studio/profile.md` does not exist → run the `/setup` flow (start with "Is this for Kangen?").
2. Otherwise read `my-studio/profile.md` and `my-studio/preferences.md` (if present).
3. Always follow `rules/core/*`. If the profile's `mode` is `kangen`, also follow every file in `rules/kangen/`.
4. Reply in the user's language mix (see the profile). Taglish in, Taglish out is fine.
5. If the profile says `script_source: own`, they write their own scripts: when they paste one, use `/my-script` and voice
   it word for word. Don't offer to rewrite unless they ask. Anyone can paste their own script any time, same flow.

## The engine
Everything runs through `.venv/bin/python -m reelkit <command>`:
`doctor` · `sheet <video> <out.jpg>` · `checklist [--open]` · `checklist tick <id>` · `fetch <url|file>` · `transcribe <video>` · `broll [tag]` ·
`voice check|test|key|use <id>|clone <name> <files>` · `music list|make [names]` · `reel <slug> [--from step]` ·
`approve <slug>` · `update` · `sanitize`.

A reel lives in `my-studio/scripts/<slug>/`: `script.txt` (the exact words to voice), `reel.json` (the edit plan),
then `vo.mp3`/`vo.json`, `comp/`, `qc.jpg`. Output: `my-studio/renders/review/<slug>.mp4`, then `renders/export/` once approved.

### reel.json
```json
{"slug": "tikman-muna", "title": "Tikman muna", "music": "indie-folk",
 "hook": {"html": "First words on screen", "until": "phrase where captions take over"},
 "scenes": [{"id": "hook", "at": 0, "clip": "pour.MOV", "in": 0.5, "look": "normal"},
            {"id": "story", "at": "phrase in script", "clip": "folder/clip.MOV"}],
 "cards": [{"id": "c1", "from": "phrase", "to": "phrase or END", "html": "<b>Short card</b>"}],
 "sources": [{"id": "s1", "from": "phrase", "to": "phrase", "text": "Author A, Author B. Journal, 2024."}],
 "chips": [], "mute_captions": [["phrase", "END"]], "display": {"K-Eight": "K8"}, "end_pad": 1.0}
```
- Anchors are exact phrases from `script.txt` (case and punctuation matter); `["anchor", "phrase"]` means the phrase after the anchor.
- One scene per spoken line or phrase. Clips are paths inside `my-studio/broll-inbox/`, chosen by their tags (`broll` command).
- The last scene uses a clip tagged `end-shot`.
- If the engine says a phrase isn't found, it suggests the closest match. Fix the anchor, don't guess.

### Their own look
`my-studio/look/look.css` (+ `look/fonts/`) layers their brand fonts and colours over the default. Set it up with `/look`.
It may restyle text, never move it; the engine refuses position and size properties so text stays out of the red zones.

## Approval gates (never skip)
1. The **script** is approved by the user before any voiceover credits are spent.
2. Before showing a reel, **look at `qc.jpg` yourself** against the script: right clip on each line, nothing readable in the red zones, the ending shot is their end shot. Fix and re-run before showing.
3. The **reel** is approved by the user before `approve`.
4. Spending credits on music or a professional clone: say what it costs first, then ask.

## Preferences
When the user says "remember…", "from now on…", or corrects your style, add one line to `my-studio/preferences.md`.
Never edit `CLAUDE.md`, `rules/` or `reelkit/` to store a preference; updates would overwrite it.

## Never
- Print, repeat or screenshot an API key. Keys go in with `printf '%s' "<key>" | .venv/bin/python -m reelkit voice key`, and you only ever show the last 4 characters.
- Post to social media, or log in to anyone's accounts. The user uploads the finished MP4 themselves.
- Copy a reference video's words, footage or music (see `rules/core/sourcing-references.md`).
- Write outside this folder, or move/delete the user's clips.
- Install anything without saying what it is and getting a yes.

## When something breaks
Run `doctor`, read the error, explain it in one sentence and give the fix. If a download fails, ask for the saved or
screen-recorded file. If a render fails, re-run from that step with `--from`. Keep going; don't leave the user stuck.
