# Math Content Farm

Pipeline for polished vertical mathematical Shorts: structured content and director models → storyboard → optional voice → Manim → ASS captions → FFmpeg → QA frames. The deterministic MVP explains why `0.999... = 1`; the typed artifacts are ready for future LLM generators and other content domains.

## Windows setup

Requirements: Python 3.11+, FFmpeg/FFprobe, and Git. The current scene uses Pango text instead of LaTeX, so a TeX distribution is not required for the MVP.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

For optional ElevenLabs narration, fill `ELEVENLABS_API_KEY`, `ELEVENLABS_VOICE_ID`, and `ELEVENLABS_MODEL_ID` in `.env`. Never commit that file. Voice generation is abstracted but the MVP CLI currently uses the stable no-voice route.

## Run

Fast 540×960 at 30 FPS preview:

```powershell
python -m app.main create --no-voice --preview
```

Full 1080×1920 at 60 FPS render:

```powershell
python -m app.main create --no-voice
```

Add `--job-id demo_001` for a stable output name or `--debug` to show the safe frame. Each job preserves `idea.json`, `script.json`, `director.json`, `storyboard.json`, alignment metadata, generated scene, captions, logs, videos, and 10 review frames. Heavy media is intentionally ignored by Git.

## Tests and QA

```powershell
pytest
ffprobe jobs\<job_id>\final.mp4
```

Inspect `jobs/<job_id>/review_frames/` for mobile-safe layout, caption collisions, pacing, and payoff clarity. The style source is `config/style.yaml`; avoid scattering visual constants through the code.

## Git workflow

Use focused Conventional Commits, inspect `git diff` before committing, and push each completed stage to `main`. Secrets and generated media must remain untracked.
