---
name: zhongyi-greeting-card-animation
description: Produce two-version (Mandarin Traditional Chinese + Taigi/Taiwanese Hokkien) code-animated greeting-card videos with three child characters （阿忠/小義/小豆苗）, including script, assets, TTS voices, subtitles, rendering, review gates and finalization.
---

# Zhongyi Greeting Card Animation Skill

Read `references/workflow-zh-tw.md` first — it is the full standard workflow (Traditional Chinese). Summary:

- Code animation compositing (Python PIL + ffmpeg), never generative video for the body.
- Mandarin (Traditional Chinese) version: Breeze TTS 2 fixed child voices via Colab CLI; chorus split into short phrases and time-aligned; homophone synthesis for easily mispronounced characters, correct characters in subtitles.
- Taigi (Taiwanese Hokkien) version: rewrite Mandarin lines into Taigi colloquial sentences → write Hanzi with MOE recommended characters (sutian.moe.edu.tw first) → mark Tai-lo romanization (citation tones) → OmniVoice voice-design child voices (seed 1234) → subtitles Hanzi large + Tai-lo small.
- Review gates at every stage; versioned filenames, never overwrite; final copy saved as official version only after user approval.
- Scripts: `scripts/render_mandarin_traditional_chinese.py`, `scripts/render_taigi_taiwanese_hokkien.py` (reference implementations from the 2026 Christmas/New Year card; adapt asset paths per project).
- Version guides: `mandarin-traditional-chinese/README.md`, `taigi-taiwanese-hokkien/README.md`.
