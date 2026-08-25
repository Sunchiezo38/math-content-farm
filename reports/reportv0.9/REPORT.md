# Task009 — Local Open-Source Russian TTS Bakeoff

STATUS: SUCCESS — two meaningfully different local engines produced five valid Russian full-narration auditions.
BASELINE_SHA: 16d550ae6424a9b82ea41dadc4f829e88aeb1f58
BRANCH: feat/reuleaux-short-v01
HEAD_SHA: a84f7ac0ab76a92515e9e3050695760604ef2b46 (bakeoff content commit; followed by metadata-only handoff)
COMMITS_ADDED: 2
TESTS: PASS — 15 passed in 17.45 s
HARDWARE: Windows 10 Home 64-bit; AMD Ryzen 7 5700X (8C/16T); 32 GB RAM; NVIDIA RTX 2070 SUPER 8 GB
CUDA: Hardware/driver present (NVIDIA driver 610.74), but isolated PyTorch wheels were CPU-only; torch.cuda.is_available() = false
CHATTERBOX_STATUS: SUCCESS
CHATTERBOX_MODEL: ResembleAI/chatterbox, ChatterboxMultilingualTTS, t3_model=v3, model revision 5bb1f6ee58e50c3b8d408bc82a6d3740c2db6e18
CHATTERBOX_AUDITIONS: 3 — neutral, curious, documentary
QWEN_STATUS: SUCCESS
QWEN_MODEL: Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice, model revision 85e237c12c027371202489a0ec509ded67b5e4b5
QWEN_AUDITIONS: 2 — Ryan, Aiden
KOKORO_STATUS: FAILED — bounded compatibility attempt stopped because the provided RuG2P frontend requires an unavailable eSpeak NG shared library after Python 3.13 dependency conflicts
KOKORO_MODEL: zaakirio/kokoro-ru revision 27d078fe1c0cab919613a64e906919214385f21d; weights downloaded outside Git but no audition generated
KOKORO_AUDITIONS: 0
PIPER_STATUS: SKIPPED — optional baseline unnecessary after two engines succeeded
AUDITION_PREVIEW: media/tts_auditions_preview.mp3 (71.72 s, mono MP3, fixed documented order)
FASTEST_ENGINE: Qwen3-TTS by measured RTF (best 4.90 vs Chatterbox best 5.73); speed is not a winner criterion
SHORTEST_NATURAL_DURATION: Subjective naturalness pending; shortest technical output is Chatterbox documentary at 11.44 s
LICENSE_SNAPSHOT: design/tts_licensing_snapshot.md
SECRET_SCAN: PASS — exact-value and sensitive-pattern scans passed; no weights/caches staged
REPORT_V09_ON_GITHUB: YES
REPORT_V09_ZIP: reports/reportv0.9.zip
GIT_PUSH: PASS — bakeoff content commit pushed; metadata-only handoff follows
MAIN_MERGED: NO

WINNER: PENDING HUMAN/CHATGPT REVIEW

## Results and limits

All five successful auditions use the exact approved narration with unchanged punctuation and words. They are local inference outputs from public model weights; no cloud TTS API was used.

Chatterbox generated 11.44–13.52 s audio at -16.82 to -15.59 LUFS, but every audition reached approximately 0 dBFS. Its runtime warned that the optional `russian_text_stresser` component was unavailable, so lexical stress requires careful human review.

Qwen generated 15.28–16.16 s audio. Ryan measured -21.55 LUFS / -3.32 dBFS; Aiden measured -15.24 LUFS / -0.73 dBFS. Both used plain normalized Russian with no stress-mark experiment.

No local ASR stack existed before Task009, so automated transcription/WER was explicitly skipped. No large ASR stack was installed. Objective file/format/level/timing metrics do not establish subjective voice quality.

Kokoro was attempted after the two larger engines. The upstream package pins Python below 3.13 and NumPy 1.26.4; a minimal Russian-only dependency route got as far as RuG2P initialization, which then required a missing native eSpeak NG library. The task directs avoiding excessive environment-conflict work, so no Kokoro audio is claimed.

No Reuleaux visual, scene, storyboard, timing, caption, final video, loop, rail, or support-geometry file was changed.
