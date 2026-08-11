# Math Content Farm

Pipeline for polished vertical mathematical Shorts: structured content and director models → storyboard → optional ElevenLabs voice → Manim → ASS captions → FFmpeg → QA frames. The current production Short explains why `0.999... = 1`.

## Windows setup

Requirements: Python 3.11+, FFmpeg/FFprobe, and Git. The scene uses Pango text, so a TeX distribution is not required.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

For ElevenLabs narration, set `ELEVENLABS_API_KEY` and `ELEVENLABS_VOICE_ID` in the local `.env`. `ELEVENLABS_MODEL_ID` defaults to `eleven_multilingual_v2` when blank. Never commit `.env`; credentials are read only at runtime and are not written to job artifacts.

## Render

Fast 540×960 at 30 FPS no-voice preview:

```powershell
python -m app.main create --no-voice --preview --job-id v02_preview
```

Full 1080×1920 at 60 FPS no-voice render:

```powershell
python -m app.main create --no-voice --job-id v02_final
```

Audio-first voiced render using ElevenLabs timestamps:

```powershell
python -m app.main create --job-id v02_voiced_final
```

The voiced path generates `voice.mp3` first, converts its alignment into storyboard timings, renders visuals and captions from that timeline, and finally muxes the narration. Missing credentials produce an explicit configuration error instead of silently making a no-voice file.

Each job preserves `idea.json`, `script.json`, `director.json`, `storyboard.json`, `alignment.json`, the generated scene, captions, logs, videos, and review frames. Heavy media is ignored by Git.

## Tests and QA

```powershell
pytest
ffprobe jobs\<job_id>\final.mp4
```

Inspect `jobs/<job_id>/review_frames/` and short frame sequences around the decimal shift, cancellation, `x = 1`, marker collision, and final reveal. The style source is `config/style.yaml`.
