# Mandarin Version （國語版（繁體中文）)

- Script/storyboard with numbered lines; chorus/countdown split into short phrases.
- Hand-drawn backgrounds from real photos; text typeset in post, never generated in images.
- Character continuity rules: fixed pose sprites, whole-body transforms only, mouth overlay with original smile fully erased (small, low in face), irregular blinking, slow occasional direct-cut pose changes (never on beats, no crossfade), badge color-positioned inside yellow uniform or omitted when blocked.
- Voices: Breeze TTS 2 fixed child-voice cloning via Colab CLI; chorus phrase-aligned; homophone synthesis for mispronunciations with correct subtitles; dry-voice audition before film.
- Render: 1280x720, 24fps, PIL + ffmpeg; Traditional Chinese subtitles; locally synthesized music/SFX.
- Reference script: `../scripts/render_mandarin_traditional_chinese.py`
- Full details: `../references/workflow-zh-tw.md` section 1.
