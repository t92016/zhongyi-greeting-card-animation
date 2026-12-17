# Taigi Version （台語版 / Taiwanese Hokkien)

Orthodox order: Mandarin line → rewrite as Taigi colloquial sentence → Hanzi with MOE
recommended characters → Tai-lo romanization (citation tones) → TTS from Tai-lo.

Key sources (MOE first):
- 教育部臺灣台語常用詞辭典: https://sutian.moe.edu.tw/
- Dictionary downloads: https://sutian.moe.edu.tw/zh-hant/siongkuantsuguan/
- 臺灣台語推薦用字700字表 PDF: https://language.moe.gov.tw/uploads/files/17576672831025.pdf
- 漢字選用原則 PDF: https://language.moe.gov.tw/uploads/files/17579920231821.pdf
- Tai-lo handbook PDF: https://english.moe.gov.tw/public/Attachment/871614393171.pdf
- Auxiliary check only: https://translate.lohankha.tw/

Voices: OmniVoice-Taigi voice-design child voices, seed 1234
（阿忠 male/high, 小義 female/high, 小豆苗 female/very high), language `nan`, 24kHz.
Batch-generate all lines in one Colab session; accumulate fixes; single-word fixes
audition first (e.g. 澆水 = 沃水 ak-tsui, not tsiàu-tsui).

Subtitles: Hanzi 28px + Tai-lo 17px (Noto Sans Bold for checked-tone marks), bar height 76px at 1280x720.
Reference script: `../scripts/render_taigi_taiwanese_hokkien.py`
Full details: `../references/workflow-zh-tw.md` section 2.
