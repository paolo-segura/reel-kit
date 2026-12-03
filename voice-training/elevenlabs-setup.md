# ElevenLabs setup

Check current plan names and prices on elevenlabs.io/pricing before choosing. They change.

## 1. Account + plan
- Sign up at elevenlabs.io.
- **Starter** (low monthly cost): instant voice clone, commercial use. Good for trying the kit.
- **Creator** (higher): professional voice clone (sounds much more like you) and more credits per month. Pick this once you post weekly.
- Free plans don't allow commercial use. Your reels are commercial.

## 2. API key
1. elevenlabs.io → your profile (bottom left) → **API Keys** → **Create**.
2. Give it a name like "Reel Kit". Allow Text to Speech, Speech to Text, Voices and Music.
3. Copy the key and paste it to Claude when it asks. Claude saves it in `my-studio/.env` on your laptop only.
4. Never post the key anywhere or put it in a screenshot.

## 3a. Instant clone (Starter)
Record 1–3 minutes using a script from this folder, save it as an audio file, and tell Claude: "Make my voice clone from <file>". Claude uploads it and saves your voice ID.

## 3b. Professional clone (Creator)
1. elevenlabs.io → **Voices** → **Add a new voice** → **Professional Voice Clone**.
2. Upload 30+ minutes (all the scripts in your language, plus free talk).
3. Verify it's your voice (ElevenLabs asks you to read a short line).
4. Training takes a few hours. When it's done, copy the voice ID (Voices → your voice → the ID button) and give it to Claude.

## 4. Test
Tell Claude "play my test voice". If it sounds like reading, record again with more energy. If a word sounds wrong, tell Claude to add a respelling.
