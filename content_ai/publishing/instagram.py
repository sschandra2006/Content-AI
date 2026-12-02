"""
Instagram Reels Publisher Adapter.
Uploads local vertical Reels directly via Meta Instagram Graph API v21.0
resumable upload (or hosted media URL when provided).
"""
import logging
from pathlib import Path
import time
from typing import Any, Dict, Optional

import httpx

from content_ai.accounts.models import AccountProfile
from content_ai.publishing.base import BasePublisher

logger = logging.getLogger(__name__)

GRAPH_API_BASE = "https://graph.facebook.com/v21.0"
RUPLOAD_BASE = "https://rupload.facebook.com/ig-api-upload/v21.0"


class InstagramPublisher(BasePublisher):
    """Publishes vertical Reels and feed media to Instagram Business/Creator accounts."""

    def _resolve_auth(self, account: AccountProfile) -> tuple[str, str]:
        c = account.credentials
        token = c.access_token or ""
        ig_user_id = (c.session_data or {}).get("ig_user_id") or (c.username if c.username and c.username.isdigit() else "")
        if not token or not ig_user_id:
            raise ValueError(
                f"Instagram account {account.handle} requires Graph API access_token and ig_user_id. "
                "Run 'python cli.py account connect-instagram' first."
            )
        return str(ig_user_id), token

    @staticmethod
    def verify_account(ig_user_id: str, access_token: str) -> Dict[str, Any]:
        """Verify IG User ID and Graph API access token against Meta Graph API."""
        with httpx.Client(timeout=20.0) as client:
            res = client.get(
                f"{GRAPH_API_BASE}/{ig_user_id}",
                params={"fields": "id,username", "access_token": access_token},
            )
            res.raise_for_status()
            return res.json()

    def _wait_until_ready(self, client: httpx.Client, creation_id: str, token: str, timeout_sec: float = 120.0) -> None:
        deadline = time.monotonic() + timeout_sec
        while time.monotonic() < deadline:
            res = client.get(
                f"{GRAPH_API_BASE}/{creation_id}",
                params={"fields": "status_code,status", "access_token": token},
            )
            res.raise_for_status()
            data = res.json()
            code = data.get("status_code")
            if code == "FINISHED":
                return
            if code in ("ERROR", "EXPIRED"):
                raise RuntimeError(f"Instagram media processing failed ({code}): {data}")
            time.sleep(2.0)
        raise TimeoutError(f"Instagram container '{creation_id}' did not finish within {timeout_sec}s.")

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

        ig_user_id, token = self._resolve_auth(account)
        opts = options or {}
        video_url = opts.get("video_url")

        logger.info(f"Publishing Reel to Instagram {account.handle} ({ig_user_id})...")
        with httpx.Client(timeout=120.0) as client:
            if video_url:
                create_res = client.post(
                    f"{GRAPH_API_BASE}/{ig_user_id}/media",
                    data={
                        "media_type": "REELS",
                        "video_url": video_url,
                        "caption": caption,
                        "access_token": token,
                    },
                )
                create_res.raise_for_status()
                creation_id = create_res.json()["id"]
            else:
                create_res = client.post(
                    f"{GRAPH_API_BASE}/{ig_user_id}/media",
                    data={
                        "media_type": "REELS",
                        "upload_type": "resumable",
                        "caption": caption,
                        "access_token": token,
                    },
                )
                create_res.raise_for_status()
                container = create_res.json()
                creation_id = container["id"]
                upload_uri = container.get("uri") or f"{RUPLOAD_BASE}/{creation_id}"
                video_bytes = v_path.read_bytes()
                up_res = client.post(
                    upload_uri,
                    headers={
                        "Authorization": f"OAuth {token}",
                        "offset": "0",
                        "file_size": str(len(video_bytes)),
                    },
                    content=video_bytes,
                )
                up_res.raise_for_status()

            self._wait_until_ready(client, creation_id, token)

            pub_res = client.post(
                f"{GRAPH_API_BASE}/{ig_user_id}/media_publish",
                data={"creation_id": creation_id, "access_token": token},
            )
            pub_res.raise_for_status()
            media_id = pub_res.json()["id"]

            link_res = client.get(
                f"{GRAPH_API_BASE}/{media_id}",
                params={"fields": "permalink", "access_token": token},
            )
            permalink = link_res.json().get("permalink", "") if link_res.is_success else ""

        return {
            "status": "SUCCESS",
            "platform": "instagram",
            "account_handle": account.handle,
            "account_id": account.id,
            "media_id": media_id,
            "permalink": permalink or f"https://www.instagram.com/reel/{media_id}/",
            "video_path": str(v_path),
        }

    def publish_image(self, image_path: str, caption: str, account: AccountProfile, image_url: Optional[str] = None) -> Dict[str, Any]:
        """Publishes a single photo post to Instagram using a public image URL."""
        img_p = Path(image_path).resolve()
        if not img_p.exists():
            raise FileNotFoundError(f"Image not found: {img_p}")
        ig_user_id, token = self._resolve_auth(account)
        if not image_url:
            raise ValueError("Instagram Graph API photo posts require a public 'image_url'.")
        with httpx.Client(timeout=30.0) as client:
            c_res = client.post(
                f"{GRAPH_API_BASE}/{ig_user_id}/media",
                data={"image_url": image_url, "caption": caption, "access_token": token},
            )
            c_res.raise_for_status()
            creation_id = c_res.json()["id"]
            p_res = client.post(
                f"{GRAPH_API_BASE}/{ig_user_id}/media_publish",
                data={"creation_id": creation_id, "access_token": token},
            )
            p_res.raise_for_status()
            media_id = p_res.json()["id"]
        return {
            "status": "SUCCESS",
            "platform": "instagram",
            "account_handle": account.handle,
            "account_id": account.id,
            "media_id": media_id,
            "permalink": f"https://www.instagram.com/p/{media_id}/",
            "image_path": str(img_p),
        }

    def publish_carousel(self, slide_paths: list[str], caption: str, account: AccountProfile) -> Dict[str, Any]:
        """Requires public HTTPS URLs per slide for Meta Graph API carousels."""
        if not slide_paths:
            raise ValueError("Carousel requires at least 1 image slide.")
        self._resolve_auth(account)
        raise NotImplementedError("Instagram Graph API carousels require hosted HTTPS URLs per slide.")
