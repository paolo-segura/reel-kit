# Reel Kit

Turn any reel you like into your own: same idea, your story, your cloned voice, your B-roll. Runs on your Mac with
[Claude Code](https://claude.com/claude-code) and [ElevenLabs](https://elevenlabs.io).

**Start here:** install Claude Code, then open the **Terminal** app and paste this one line
(it also updates the kit when you run it again):

```
[ -d ~/reel-kit ] && git -C ~/reel-kit pull --ff-only || git clone https://github.com/<GITHUB_USER>/reel-kit ~/reel-kit; cd ~/reel-kit && claude "Set up my Reel Kit"
```

Every day after that: open Terminal, type `cd ~/reel-kit && claude`, and talk to it.

- Works for Kangen distributors (built-in compliance rules) and any other business (it interviews you first).
- Everything personal (your profile, voice key, clips, reels) stays in `my-studio/` on your laptop and is never uploaded.
- Mac only for now.

MIT licensed. Fonts: TikTok Sans (SIL Open Font License, see `reelkit/assets/fonts/OFL.txt`).
