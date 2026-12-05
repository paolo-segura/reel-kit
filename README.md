# Reel Kit

Turn any reel you like into your own: same idea, your story, your cloned voice, your B-roll. Runs on your Mac or Windows PC with
[Claude Code](https://claude.com/claude-code) and [ElevenLabs](https://elevenlabs.io).

**Start here:** open Claude Code (the Claude desktop app, or `claude` in Terminal) and paste this prompt.
Paste it again any time to update:

```
Install Reel Kit from https://github.com/paolo-segura/reel-kit into ~/reel-kit (or update it if it's already there), then read ~/reel-kit/START.md and follow it. If git is missing, help me install Apple's command line tools first.
```

Then start Claude Code in the `reel-kit` folder and say "Set up my Reel Kit". Every day after that: open Claude Code
in `reel-kit` and talk to it.

Prefer Terminal? This line downloads or updates the kit and starts Claude inside it:

```
[ -d ~/reel-kit ] && git -C ~/reel-kit pull --ff-only || git clone https://github.com/paolo-segura/reel-kit ~/reel-kit; cd ~/reel-kit && claude "Set up my Reel Kit"
```

- Works for Kangen distributors (built-in compliance rules) and any other business (it interviews you first).
- Already write your own scripts? Paste one and it's voiced word for word (`/my-script`). Brand fonts and colours: `/look`.
- Everything personal (your profile, voice key, clips, reels) stays in `my-studio/` on your laptop and is never uploaded.
- Mac or Windows 10/11. On Windows, install [Git for Windows](https://git-scm.com/download/win) first (Claude Code needs it). Keep the kit out of OneDrive folders.

MIT licensed. Fonts: TikTok Sans (SIL Open Font License, see `reelkit/assets/fonts/OFL.txt`).
