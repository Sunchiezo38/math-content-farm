"""Idempotent official YouTube Data API v3 uploader."""
from __future__ import annotations
import hashlib, json, os
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCOPE = "https://www.googleapis.com/auth/youtube.upload"

class OAuthRequired(RuntimeError):
    code = "USER_OAUTH_REQUIRED"

def publication_mode() -> str:
    return os.getenv("YOUTUBE_PUBLICATION_MODE", "private").strip().lower() if os.getenv("YOUTUBE_PUBLICATION_MODE", "private").strip().lower() in {"private", "public"} else "private"

def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

class YouTubePublisher:
    def __init__(self, secrets_root: Path = ROOT / ".secrets"):
        self.client_secret = secrets_root / "youtube_client_secret.json"; self.token = secrets_root / "youtube_token.json"
    def configured(self) -> bool: return self.client_secret.is_file() and self.token.is_file()
    def auth(self) -> None:
        if not self.client_secret.exists(): raise OAuthRequired("USER_OAUTH_REQUIRED: .secrets/youtube_client_secret.json is missing")
        from google_auth_oauthlib.flow import InstalledAppFlow
        flow = InstalledAppFlow.from_client_secrets_file(str(self.client_secret), [SCOPE]); creds = flow.run_local_server(port=0)
        self.token.parent.mkdir(parents=True, exist_ok=True); self.token.write_text(creds.to_json(), encoding="utf-8")
    def upload(self, job: Path) -> dict:
        final = job / "render/final.mp4" if (job / "render/final.mp4").exists() else job / "final.mp4"; metadata_path = job / "metadata.json"; publication = job / "publication/youtube.json"
        if not final.exists() or not metadata_path.exists(): raise FileNotFoundError("final.mp4 and metadata.json are required")
        digest = sha256(final)
        if publication.exists():
            prior = json.loads(publication.read_text(encoding="utf-8"))
            if prior.get("final_video_sha256") == digest: return prior | {"duplicate_prevented": True}
        if not self.configured(): raise OAuthRequired("USER_OAUTH_REQUIRED: run `python -m app.cli youtube auth`")
        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build
        from googleapiclient.http import MediaFileUpload
        data = json.loads(metadata_path.read_text(encoding="utf-8")); privacy = "public" if publication_mode() == "public" else "private"
        api = build("youtube", "v3", credentials=Credentials.from_authorized_user_file(str(self.token), [SCOPE]))
        request = api.videos().insert(part="snippet,status", body={"snippet": {"title": data["title"], "description": data["description"], "tags": data.get("tags", []), "categoryId": str(data.get("category", "27")), "defaultLanguage": "ru"}, "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False}}, media_body=MediaFileUpload(str(final), mimetype="video/mp4", resumable=True))
        response = request.execute(); payload = {"video_id": response["id"], "upload_timestamp": datetime.now(timezone.utc).isoformat(), "privacy_status": privacy, "title": data["title"], "final_video_sha256": digest, "run_manifest_sha256": sha256(job / "manifest/run_manifest.json")}
        publication.parent.mkdir(parents=True, exist_ok=True); publication.write_text(json.dumps(payload, indent=2, ensure_ascii=False)+"\n", encoding="utf-8"); return payload
