# Kangen interview

Ask one question at a time, in the user's language. Keep it warm and short. Accept Taglish answers.

1. What name do you use on camera, and in captions?
2. Which city or area do you serve? (Used in captions only if they want it.)
3. How did you first try Kangen Water, and what made you get your own machine? Get the real story: who, where, what they noticed. Mark anything they're unsure about.
4. Which machines do you actually own? (Only these get "I use this" lines.)
5. What do you notice in your own routine since? Lived experience only: no health outcomes.
6. What should people do after watching: message you a word (which word?), or tap a link in your bio (which link)?
7. Which languages do you speak in your reels: Tagalog, Taglish, English, Bisaya…? Mostly which?
8. Who are you talking to? (Families, young professionals, athletes, moms…)
9. What do you never want to say or show? (Add to `banned`.)
10. Any words the voice clone says wrong? (Start with `Kangen: Kanggen`.)

11. Do you already write your own scripts, or do you want me to write them from reels you like? (Both work any day; this sets the default.)
Then write `my-studio/profile.md`, read the yaml block back to them and ask "Tama ba lahat?" before saving.

```yaml
mode: kangen
name: <on-camera name>
languages: [<main language>, <second>]
cta: "<their exact CTA line>"
respell: {Kangen: Kanggen}
end_tags: [end-shot]
script_source: write   # or: own (they bring finished scripts)
banned: [cure, heal, "FDA approved", <their own additions>]
```

Below the yaml block, write short sections: **Story** (their origin, in their words), **Machines owned**, **Audience**, **Tone notes**.
