"""Helpers for parsing and normalizing YouTube links and timestamps."""

from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import parse_qs, urlparse

_VIDEO_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")

_HOSTS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "music.youtube.com",
    "youtu.be",
}


class InvalidYouTubeUrl(ValueError):
    """Raised when a submitted link doesn't look like a YouTube video."""


@dataclass
class ParsedRequest:
    video_id: str
    url: str
    start_seconds: int | None


def _extract_video_id(parsed) -> str | None:
    host = parsed.netloc.lower()
    if host not in _HOSTS:
        return None

    if host == "youtu.be":
        video_id = parsed.path.lstrip("/")
        return video_id if _VIDEO_ID_RE.match(video_id) else None

    if parsed.path == "/watch":
        query = parse_qs(parsed.query)
        video_id = query.get("v", [None])[0]
        return video_id if video_id and _VIDEO_ID_RE.match(video_id) else None

    for prefix in ("/shorts/", "/embed/", "/live/"):
        if parsed.path.startswith(prefix):
            video_id = parsed.path[len(prefix):].split("/")[0]
            return video_id if _VIDEO_ID_RE.match(video_id) else None

    return None


def parse_timestamp(raw: str | None) -> int | None:
    """Parse a user-supplied timestamp into whole seconds.

    Accepts plain seconds ("83"), "mm:ss", "hh:mm:ss", or a YouTube-style
    suffix like "83s". Returns None for blank input.
    """
    if raw is None:
        return None
    raw = raw.strip().lower()
    if not raw:
        return None

    if raw.endswith("s") and raw[:-1].isdigit():
        raw = raw[:-1]

    if raw.isdigit():
        return int(raw)

    parts = raw.split(":")
    if not all(part.isdigit() for part in parts):
        raise InvalidYouTubeUrl(f"Could not understand timestamp '{raw}'")

    parts = [int(part) for part in parts]
    seconds = 0
    for part in parts:
        seconds = seconds * 60 + part
    return seconds


def _timestamp_from_url(parsed) -> int | None:
    query = parse_qs(parsed.query)
    for key in ("t", "start"):
        if key in query:
            try:
                return parse_timestamp(query[key][0])
            except InvalidYouTubeUrl:
                return None
    return None


def parse_youtube_request(url: str, timestamp: str | None = None) -> ParsedRequest:
    """Validate a submitted YouTube URL and resolve its start timestamp.

    An explicit `timestamp` argument takes precedence over any `t=`/`start=`
    parameter already present in the URL.
    """
    if not url or not url.strip():
        raise InvalidYouTubeUrl("A YouTube link is required")

    url = url.strip()
    parsed = urlparse(url if "://" in url else f"https://{url}")

    video_id = _extract_video_id(parsed)
    if not video_id:
        raise InvalidYouTubeUrl(f"'{url}' doesn't look like a YouTube video link")

    start_seconds = parse_timestamp(timestamp) if timestamp else _timestamp_from_url(parsed)

    clean_url = f"https://www.youtube.com/watch?v={video_id}"
    return ParsedRequest(video_id=video_id, url=clean_url, start_seconds=start_seconds)
