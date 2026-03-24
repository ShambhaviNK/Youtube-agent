"""
YouTube Data Agent – fetches channel info and video statistics via YouTube Data API v3.
Docs: https://developers.google.com/youtube/v3
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

import requests

from config import MAX_VIDEOS_TO_FETCH, YOUTUBE_API_KEY


@dataclass
class VideoStats:
    """Stats for a single video."""
    video_id: str
    title: str
    published_at: str
    views: int
    likes: int
    comments: int
    duration: str | None = None


@dataclass
class ChannelData:
    """Aggregated channel and videos data from YouTube API."""
    channel_id: str
    title: str
    description: str
    subscriber_count: int
    video_count: int
    view_count: int
    custom_url: str | None
    thumbnails: dict[str, Any]
    videos: list[VideoStats] = field(default_factory=list)
    error: str | None = None


def _parse_channel_identifier(url_or_input: str) -> tuple[str | None, str | None]:
    """
    Parse YouTube channel URL or handle into (channel_id, handle).
    Returns (id, None) for /channel/UC..., (None, handle) for @handle or /@handle.
    """
    url_or_input = (url_or_input or "").strip()
    if not url_or_input:
        return None, None

    # Already a channel ID (UC...)
    if re.match(r"^UC[\w-]{22}$", url_or_input, re.IGNORECASE):
        return url_or_input, None

    # @handle (no URL)
    if url_or_input.startswith("@"):
        return None, url_or_input[1:].strip()
    if not url_or_input.startswith("http") and "/" not in url_or_input and " " not in url_or_input:
        return None, url_or_input.lstrip("@")

    # URL patterns
    # https://www.youtube.com/channel/UCxxxx
    m = re.search(r"youtube\.com/channel/(UC[\w-]{22})", url_or_input, re.IGNORECASE)
    if m:
        return m.group(1), None

    # https://www.youtube.com/@Handle
    m = re.search(r"youtube\.com/@([\w.-]+)", url_or_input, re.IGNORECASE)
    if m:
        return None, m.group(1)

    # https://www.youtube.com/c/Name or /user/Name - we cannot resolve without API; try as handle
    m = re.search(r"youtube\.com/(?:c|user)/([\w.-]+)", url_or_input, re.IGNORECASE)
    if m:
        return None, m.group(1)

    return None, None


class YouTubeDataAgent:
    """Fetches channel and video data using YouTube Data API v3 (API key only)."""

    BASE = "https://www.googleapis.com/youtube/v3"

    def __init__(self, api_key: str | None = None):
        self.api_key = (api_key or YOUTUBE_API_KEY).strip()
        if not self.api_key:
            raise ValueError("YOUTUBE_API_KEY is required. Set it in .env or pass to YouTubeDataAgent(api_key=...)")

    def _get(self, endpoint: str, params: dict[str, Any]) -> dict[str, Any]:
        params.setdefault("key", self.api_key)
        r = requests.get(f"{self.BASE}/{endpoint}", params=params, timeout=15)
        r.raise_for_status()
        return r.json()

    def resolve_channel_id(self, url_or_input: str) -> str | None:
        """Resolve channel URL or @handle to channel ID."""
        channel_id, handle = _parse_channel_identifier(url_or_input)
        if channel_id:
            return channel_id
        if handle:
            data = self._get("channels", {"part": "id", "forHandle": handle})
            items = data.get("items") or []
            if items:
                return items[0].get("id")
            # forUsername is deprecated for most channels; try it as fallback
            data = self._get("channels", {"part": "id", "forUsername": handle})
            items = data.get("items") or []
            if items:
                return items[0].get("id")
        return None

    def fetch_channel_data(self, channel_url_or_id: str) -> ChannelData:
        """
        Fetch channel metadata and recent video statistics.
        Accepts: channel URL (e.g. youtube.com/channel/UC... or youtube.com/@Handle) or channel ID.
        """
        channel_id = self.resolve_channel_id(channel_url_or_id)
        if not channel_id:
            return ChannelData(
                channel_id="",
                title="",
                description="",
                subscriber_count=0,
                video_count=0,
                view_count=0,
                custom_url=None,
                thumbnails={},
                error="Could not resolve channel. Check URL or @handle.",
            )

        # Channel snippet + statistics
        ch_res = self._get("channels", {
            "part": "snippet,statistics",
            "id": channel_id,
        })
        items = ch_res.get("items") or []
        if not items:
            return ChannelData(
                channel_id=channel_id,
                title="",
                description="",
                subscriber_count=0,
                video_count=0,
                view_count=0,
                custom_url=None,
                thumbnails={},
                error="Channel not found.",
            )

        ch = items[0]
        sn = ch.get("snippet", {})
        st = ch.get("statistics", {})

        # Uploads playlist ID
        pl_res = self._get("channels", {
            "part": "contentDetails",
            "id": channel_id,
        })
        uploads_playlist_id = None
        for pl_item in (pl_res.get("items") or []):
            uploads_playlist_id = (pl_item.get("contentDetails") or {}).get("relatedPlaylists", {}).get("uploads")
            if uploads_playlist_id:
                break

        videos: list[VideoStats] = []
        if uploads_playlist_id:
            pl_items_res = self._get("playlistItems", {
                "part": "snippet,contentDetails",
                "playlistId": uploads_playlist_id,
                "maxResults": min(50, MAX_VIDEOS_TO_FETCH),
            })
            video_ids = []
            for pl_item in (pl_items_res.get("items") or []):
                vid = (pl_item.get("contentDetails") or {}).get("videoId")
                if vid:
                    video_ids.append(vid)

            if video_ids:
                # videos.list with statistics (batch 50 per call)
                v_res = self._get("videos", {
                    "part": "snippet,statistics,contentDetails",
                    "id": ",".join(video_ids),
                })
                for v in (v_res.get("items") or []):
                    vid = v.get("id", "")
                    sn_v = v.get("snippet", {})
                    st_v = v.get("statistics", {})
                    content = v.get("contentDetails") or {}
                    videos.append(VideoStats(
                        video_id=vid,
                        title=sn_v.get("title", ""),
                        published_at=sn_v.get("publishedAt", ""),
                        views=int(st_v.get("viewCount", 0) or 0),
                        likes=int(st_v.get("likeCount", 0) or 0),
                        comments=int(st_v.get("commentCount", 0) or 0),
                        duration=content.get("duration"),
                    ))

        return ChannelData(
            channel_id=channel_id,
            title=sn.get("title", ""),
            description=sn.get("description", ""),
            subscriber_count=int(st.get("subscriberCount", 0) or 0),
            video_count=int(st.get("videoCount", 0) or 0),
            view_count=int(st.get("viewCount", 0) or 0),
            custom_url=sn.get("customUrl"),
            thumbnails=sn.get("thumbnails", {}),
            videos=videos,
        )
