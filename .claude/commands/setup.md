---
description: First-time setup, one step at a time (tools, profile, voice, B-roll, music, checklist)
---
Walk the user through setup one step at a time. After each step, say what's done and what's next in one line.

1. **Tools.** Run `./rk doctor` (if it says the kit isn't installed yet: `./rk install` after a yes). For each ❌, explain it in one sentence and run the fix after a yes. If `location` fails, help them move the folder to `~/reel-kit` first.
2. **"Is this for Kangen?"** Ask exactly this first. Then run the interview in `interview/kangen.md` or `interview/business.md`, one question at a time, and write `my-studio/profile.md`. Read the yaml back and get a yes.
   Then ask: "Do you have your own brand fonts or colours you want on your reels?" If yes, note it and run `/look` after step 9 (it needs a first reel to preview on).
3. **Claude plan.** Ask if they're on Claude Pro or Max; tick `claude_plan` if yes.
4. **ElevenLabs.** Walk them through `voice-training/elevenlabs-setup.md` steps 1–2. When they paste the key, save it with `printf '%s' "<key>" | ./rk voice key`, then run `voice check`. Never show the key back.
5. **Mic + recording.** Share the key points of `voice-training/mic-guide.md`, then the recording script for their language. Tick `mic` and `voice_recorded` when they confirm.
6. **Voice clone.** Instant: `voice clone "<name>" <audio files>`. Professional: guide them through step 3b and save the ID with `voice use <id>`. Then `voice test`, play it (`./rk open my-studio/vo/test.mp3`), and ask if it sounds like them. Tick `voice_approved` on a yes. If it sounds flat, suggest re-recording with more energy.
7. **B-roll inbox.** Explain how to get phone clips into `my-studio/broll-inbox/`: AirDrop on a Mac; on Windows, a USB cable (Photos app import), Phone Link, or Google Drive/Photos downloads. Original quality, not a messenger-compressed copy. Give a 15-shot starter list based on their profile (save to `my-studio/broll-inbox/SHOT-LIST.md`). Tell them their end shot needs at least 2 clips. When clips arrive, run `broll`, watch a contact sheet of the new ones and suggest tags; write them to `tags.csv` after they agree.
8. **Music.** Show `music list`. Explain that `music make` creates 6 starter tracks with their ElevenLabs credits; ask, then run it.
9. Run `checklist --open` and tell them the one next thing to do.
