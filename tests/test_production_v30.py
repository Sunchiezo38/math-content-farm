import json
from pathlib import Path
import pytest

from app.audio.qwen_clone import MODEL_ID, QwenCloneTTSProvider, VoiceCloneBlocked, clone_config
from app.publish.youtube import OAuthRequired, YouTubePublisher


def test_qwen_clone_is_base_icl_and_requires_local_consent_files():
    config = clone_config()
    assert config["model"] == MODEL_ID and "CustomVoice" not in MODEL_ID and config["x_vector_only_mode"] is False
    with pytest.raises(VoiceCloneBlocked): QwenCloneTTSProvider()._load()


def test_private_local_voice_and_oauth_paths_are_ignored():
    ignored = Path(".gitignore").read_text(encoding="utf-8")
    for path in (".local/", ".secrets/", "token*.json", "client_secret*.json"): assert path in ignored


def test_unconfigured_youtube_is_an_honest_oauth_blocker(tmp_path):
    publisher = YouTubePublisher(tmp_path / "secrets")
    job = tmp_path / "job"; (job / "render").mkdir(parents=True); (job / "render/final.mp4").write_bytes(b"video"); (job / "metadata.json").write_text("{}", encoding="utf-8")
    with pytest.raises(OAuthRequired): publisher.upload(job)


def test_duplicate_publication_is_not_uploaded_again(tmp_path):
    job = tmp_path / "job"; (job / "render").mkdir(parents=True); (job / "publication").mkdir(); (job / "render/final.mp4").write_bytes(b"video")
    prior = {"video_id":"abc", "final_video_sha256":"0cab1c9617404fafb35ff88ec0b3808b7b6c2b0c6bba6f4b3f91fbd8d3f8bd8a"}
    # Correct digest is calculated through the same implementation, avoiding a fake upload call.
    from app.publish.youtube import sha256
    prior["final_video_sha256"] = sha256(job / "render/final.mp4")
    (job / "publication/youtube.json").write_text(json.dumps(prior), encoding="utf-8")
    (job / "metadata.json").write_text("{}", encoding="utf-8")
    assert YouTubePublisher(tmp_path / "secrets").upload(job)["duplicate_prevented"] is True
