import os
from pathlib import Path
import requests
from app.models import VoiceResult


class ElevenLabsVoiceClient:
    def __init__(self):
        self.api_key = os.getenv("ELEVENLABS_API_KEY")
        self.voice_id = os.getenv("ELEVENLABS_VOICE_ID")
        self.model_id = os.getenv("ELEVENLABS_MODEL_ID", "eleven_multilingual_v2")

    def generate_voice(self, text: str, output_path: Path) -> VoiceResult:
        if not self.api_key or not self.voice_id:
            raise RuntimeError("ELEVENLABS_API_KEY and ELEVENLABS_VOICE_ID are required")
        response = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{self.voice_id}", headers={"xi-api-key": self.api_key, "accept": "audio/mpeg"}, json={"text": text, "model_id": self.model_id}, timeout=120)
        response.raise_for_status()
        output_path.write_bytes(response.content)
        return VoiceResult(audio_path=output_path, total_duration=0, metadata={"model_id": self.model_id})

