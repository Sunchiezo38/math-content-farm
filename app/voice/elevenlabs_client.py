import base64
import os
import subprocess
from pathlib import Path
import requests
from app.models import VoiceResult


class ElevenLabsVoiceClient:
    def __init__(self):
        self.api_key = os.getenv("ELEVENLABS_API_KEY")
        self.voice_id = os.getenv("ELEVENLABS_VOICE_ID")
        self.model_id = os.getenv("ELEVENLABS_MODEL_ID") or "eleven_multilingual_v2"

    @property
    def configured(self) -> bool:
        return bool(self.api_key and self.voice_id)

    def generate_voice(self, text: str, output_path: Path) -> VoiceResult:
        if not self.configured:
            raise RuntimeError(
                "ElevenLabs voice requires ELEVENLABS_API_KEY and "
                "ELEVENLABS_VOICE_ID in the local .env file"
            )
        response = requests.post(
            f"https://api.elevenlabs.io/v1/text-to-speech/{self.voice_id}/with-timestamps",
            headers={"xi-api-key": self.api_key, "accept": "application/json"},
            json={
                "text": text,
                "model_id": self.model_id,
                "voice_settings": {
                    "stability": 0.45,
                    "similarity_boost": 0.75,
                    "style": 0.22,
                    "speed": 1.1,
                    "use_speaker_boost": True,
                },
            },
            timeout=120,
        )
        response.raise_for_status()
        payload = response.json()
        output_path.write_bytes(base64.b64decode(payload["audio_base64"]))
        alignment = payload.get("normalized_alignment") or payload.get("alignment") or {}
        ends = alignment.get("character_end_times_seconds", [])
        duration = float(ends[-1]) if ends else _audio_duration(output_path)
        return VoiceResult(
            audio_path=output_path,
            total_duration=duration,
            alignment=[alignment] if alignment else [],
            metadata={"model_id": self.model_id, "alignment_source": "elevenlabs"},
        )


def _audio_duration(path: Path) -> float:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
        check=True,
        capture_output=True,
        text=True,
    )
    return float(result.stdout.strip())
