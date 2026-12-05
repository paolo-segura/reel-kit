# Reel Kit: install hand-off (for Claude)

You are reading this because the user pasted the install prompt into Claude somewhere **outside** `~/reel-kit`.
The kit's rules, commands and permissions only load when Claude is started *inside* the `~/reel-kit` folder, so your
only job here is to get the kit downloaded and hand the user over. Don't start setup in this session.

1. Make sure the kit is in place. If it isn't there yet:
   `git clone https://github.com/paolo-segura/reel-kit ~/reel-kit`
   If it is already there (re-pasting the prompt is how users update):
   `git -C ~/reel-kit pull --ff-only`
   If `git` is missing:
   - **Mac:** run `xcode-select --install`, tell the user to click **Install** and to tell you when it's finished, then try again.
   - **Windows:** run `winget install -e --id Git.Git`, then ask them to close and reopen Claude and paste the prompt again.
   If the pull refuses because files changed, don't force it; tell them to open the kit (step 2) and say "update my reel kit".
2. Hand over, in one of two ways:
   - **Claude desktop app** (no Terminal in sight): tell the user, in plain words:
     "Done! Now start a new Claude Code session and choose the **reel-kit** folder in your home folder
     (the one with the little house icon). Then type: **Set up my Reel Kit**."
   - **Claude in a terminal on Windows:** tell them to open a new terminal and type `cd ~/reel-kit` then
     `claude "Set up my Reel Kit"`.
   - **Claude in Terminal on a Mac** (`command -v claude` works): open a new Terminal window already inside the kit:
     `osascript -e 'tell application "Terminal" to do script "cd ~/reel-kit && claude \"Set up my Reel Kit\""' -e 'tell application "Terminal" to activate'`
     Then tell them: "A new window opened with Reel Kit. Continue there; you can close this one."
3. If Claude asks whether to trust the reel-kit folder, they should choose **Yes**: that's what lets the kit's rules load.
