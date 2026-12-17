# gpt63-astra-vibe-1217 — teardown of YouTube `JeUdBY3GJNM`

4-language (ko/en/zh/ja) teardown of **비디오언더스탠딩 | 코드깎는 노인**'s
9:06 video on using GPT 6.3 Astra's video understanding to explain and fix a
vibe-coding bug with a recorded clip.

- Live: https://dogebi.github.io/gpt63-astra-vibe-1217/
- Original: https://youtu.be/JeUdBY3GJNM (published 2026-12-17)
- App link mentioned in the video: https://kstost.github.io/CokacRecorder/
- Snapshot date: 2026-12-17

## What is here

- `index.html` (ko), `en/index.html`, `zh/index.html`, `ja/index.html` — built by `scripts/build.py`
- `styles.css` — paper editorial sheet (yt-video-teardown-site v1.5 default, adapted from local-ai-hardware-guide); light + dark themes
- `assets/theme.js` — theme toggle + wide-table scroll wrappers
- `assets/frames/*.jpg` — 5 stills cropped from the source video (bottom subtitle band removed; no faces/hands)
- `scripts/build.py` — one builder holding the `T` dict for all four locales and inline SVG charts
- `transcript.js` — original Korean auto-caption transcript (10 paragraphs)

The source mp4 is **not** hosted here. Frames are quotations; the video is the work.
Rights holders can request removal and the stills will be taken down.

## Provenance

- yt-dlp 2026.12.12: 1920×1080 60fps AV1 source, Korean original audio + auto captions (`subs.ko.vtt`)
- rea-video decompose (`--lang en --no-stems --no-asr --workers 2`): 44 shots over 545.7 s,
  average 12.4 s, confidence 0.674. Production mix by pixel statistics: code/template render
  529.1 s (96.96%), 3D render 15.23 s (2.79%), static hold 1.37 s (0.25%); classifier counts
  screen-recorded UI as code_render (no VLM). Packaging: 256 subtitle lines (hard in ×88,
  scale pop ×36, type-on ×5, fade in ×3, slide in ×1), 5 stickers, text labels ×1;
  transitions cut 11 / dissolve 16 / jump 13 / wipe 3; voice present, 201 unconfirmed SFX candidates.
- 5 stills cropped from the source at 1:24, 2:40, 5:46, 6:55, 7:50 (bottom 180 px removed).

## Rebuild

```bash
python3 scripts/build.py
```

Numbers on the page come from on-screen text or narration in the video (3m 11s / 1m 37s /
Worked for 40s, view/like counts at capture, settings values). They were not independently
re-tested. This is an unofficial study teardown, not affiliated with the creator or OpenAI.
