"""
YouTube Shorts Publisher Adapter (YouTube Data API v3 + Local OAuth2 Loopback).
Uploads vertical 9:16 videos as YouTube Shorts with resumable chunked transfer.
"""
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import logging
from pathlib import Path
from typing import Any, Dict, Optional
import urllib.parse
import webbrowser

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
import httpx

from content_ai.accounts.models import AccountProfile
from content_ai.publishing.base import BasePublisher

logger = logging.getLogger(__name__)

YOUTUBE_UPLOAD_SCOPE = "https://www.googleapis.com/auth/youtube.upload"
GOOGLE_AUTH_URI = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URI = "https://oauth2.googleapis.com/token"


def authorize_youtube_oauth(client_secrets_path: str, port: int = 8765) -> Dict[str, Any]:
    """Run local loopback OAuth2 flow from a Google OAuth desktop client JSON."""
    raw = json.loads(Path(client_secrets_path).read_text(encoding="utf-8"))
    cfg = raw.get("installed") or raw.get("web")
    if not cfg:
        raise ValueError("Invalid Google OAuth client secrets JSON (expected 'installed' or 'web').")

    client_id = cfg["client_id"]
    client_secret = cfg["client_secret"]
    redirect_uri = f"http://127.0.0.1:{port}/callback"
    captured: Dict[str, Optional[str]] = {"code": None, "error": None}

    class _CallbackHandler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            parsed = urllib.parse.urlparse(self.path)
            if parsed.path != "/callback":
                self.send_response(404)
                self.end_headers()
                return
            params = urllib.parse.parse_qs(parsed.query)
            captured["code"] = params.get("code", [None])[0]
            captured["error"] = params.get("error", [None])[0]
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            msg = "Authorization received. You can return to ContentAI." if captured["code"] else "Authorization failed."
            self.wfile.write(msg.encode("utf-8"))

        def log_message(self, format: str, *args: Any) -> None:
            pass

    auth_url = f"{GOOGLE_AUTH_URI}?" + urllib.parse.urlencode({
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": YOUTUBE_UPLOAD_SCOPE,
        "access_type": "offline",
        "prompt": "consent",
    })

    server = HTTPServer(("127.0.0.1", port), _CallbackHandler)
    try:
        print(f"\nAuthorize YouTube in browser:\n{auth_url}\n", flush=True)
        webbrowser.open(auth_url)
        while captured["code"] is None and captured["error"] is None:
            server.handle_request()
    finally:
        server.server_close()

    if captured["error"] or not captured["code"]:
        raise RuntimeError(f"YouTube OAuth failed: {captured['error'] or 'missing auth code'}")

    with httpx.Client(timeout=30.0) as client:
        res = client.post(
            GOOGLE_TOKEN_URI,
            data={
                "code": captured["code"],
                "client_id": client_id,
                "client_secret": client_secret,
                "redirect_uri": redirect_uri,
                "grant_type": "authorization_code",
            },
        )
        res.raise_for_status()
        tokens = res.json()

    return {
        "access_token": tokens["access_token"],
        "refresh_token": tokens.get("refresh_token"),
        "client_id": client_id,
        "client_secret": client_secret,
        "scopes": [YOUTUBE_UPLOAD_SCOPE],
    }


class YouTubeShortsPublisher(BasePublisher):
    """Publishes vertical MP4 reels to YouTube Shorts via YouTube Data API v3."""

    def _build_credentials(self, account: AccountProfile) -> Credentials:
        c = account.credentials
        if not (c.access_token or c.refresh_token):
            raise ValueError(
                f"YouTube account {account.handle} is missing OAuth tokens. "
                "Run 'python cli.py account connect-youtube' first."
            )
        creds = Credentials(
            token=c.access_token,
            refresh_token=c.refresh_token,
            token_uri=GOOGLE_TOKEN_URI,
            client_id=c.api_key,
            client_secret=c.api_secret,
            scopes=[YOUTUBE_UPLOAD_SCOPE],
        )
        if not creds.valid and creds.refresh_token and creds.client_id and creds.client_secret:
            creds.refresh(Request())
        return creds

    def publish(
        self,
        video_path: str,
        caption: str,
        account: AccountProfile,
        options: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        v_path = Path(video_path).resolve()
        if not v_path.exists():
            raise FileNotFoundError(f"Video file not found: {v_path}")

        opts = options or {}
        raw_title = (opts.get("title") or caption.splitlines()[0] or v_path.stem).strip()
        if "#shorts" not in raw_title.lower():
            raw_title = f"{raw_title[:92]} #Shorts".strip()
        description = caption if "#shorts" in caption.lower() else f"{caption}\n\n#Shorts #Roblox".strip()
        privacy = opts.get("privacy_status", "private")

        creds = self._build_credentials(account)
        youtube = build("youtube", "v3", credentials=creds, cache_discovery=False)

        body = {
            "snippet": {
                "title": raw_title[:100],
                "description": description[:5000],
                "tags": opts.get("tags", ["Shorts", "Roblox", "RobloxShorts"]),
                "categoryId": str(opts.get("category_id", "20")),  # 20 = Gaming
            },
            "status": {
                "privacyStatus": privacy,
                "selfDeclaredMadeForKids": bool(opts.get("made_for_kids", False)),
            },
        }
        media = MediaFileUpload(str(v_path), mimetype="video/mp4", chunksize=5 * 1024 * 1024, resumable=True)
        request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

        logger.info(f"Uploading Short '{v_path.name}' to YouTube ({account.handle}, privacy={privacy})...")
        response = None
        while response is None:
            _, response = request.next_chunk()

        video_id = response["id"]
        thumb_status = "NOT_PROVIDED"
        thumb_path = opts.get("thumbnail_path")
        if thumb_path and Path(str(thumb_path)).exists():
            tp = Path(str(thumb_path)).resolve()
            mime = "image/png" if tp.suffix.lower() == ".png" else "image/jpeg"
            try:
                youtube.thumbnails().set(
                    videoId=video_id,
                    media_body=MediaFileUpload(str(tp), mimetype=mime),
                ).execute()
                thumb_status = "UPLOADED"
            except Exception as thumb_err:
                logger.warning(f"Thumbnail upload skipped/rejected by YouTube API: {thumb_err}")
                thumb_status = f"SKIPPED: {thumb_err}"

        return {
            "status": "SUCCESS",
            "platform": "youtube_shorts",
            "account_handle": account.handle,
            "account_id": account.id,
            "video_id": video_id,
            "permalink": f"https://youtube.com/shorts/{video_id}",
            "privacy_status": privacy,
            "thumbnail_status": thumb_status,
            "video_path": str(v_path),
        }
