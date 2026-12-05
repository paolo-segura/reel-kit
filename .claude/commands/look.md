---
description: Give your reels your own brand look (fonts, colours) instead of the default
---
Set up `my-studio/look/look.css` (and `my-studio/look/fonts/`). The default look stays underneath; theirs layers on top.

1. Ask for their brand fonts and colours (a brand guide, a logo, a website, or just "dark teal and gold"). One question at a time.
2. **Fonts.** If they have font files, copy them into `my-studio/look/fonts/`. If it's a Google Font, say so and download the official file from Google Fonts after a yes. Paid fonts they don't own: suggest the closest free one.
3. Write `look.css`. Only these may change: `font-family`, `font-weight`, `font-size`, `font-style`, `letter-spacing`, `line-height`, `text-transform`, `color`, `background`, `border-radius`, `padding`, `text-shadow`, and `.shot video` filters. Never positions or box sizes: the engine refuses them, because they keep text out of Instagram's buttons. Fonts load as `src:url("fonts/<file>")`.
   The classes: `.hook` (opening line), `.cap` (captions), `.card` (+ `.card .k` label, `.card b`), `.src` (sources), `.chip`.
4. Keep it readable on a phone: captions 44–60px, strong contrast, at most 2 fonts.
5. Re-render their latest reel to show it (`reel <slug> --from prep`), look at `qc.jpg` yourself first, then open it. Adjust until they're happy.
6. To go back to the default, rename the folder to `look-off`.
