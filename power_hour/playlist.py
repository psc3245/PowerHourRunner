"""Loads an optional starter playlist from a text file.

Each line is a YouTube URL, optionally followed by a comma and a start
timestamp (e.g. "https://youtu.be/dQw4w9WgXcQ, 0:43"). Blank lines and
lines starting with # are ignored.
"""

from __future__ import annotations

from pathlib import Path

from power_hour.queue_manager import SongQueue
from power_hour.youtube import InvalidYouTubeUrl, parse_youtube_request


def load_playlist(path: str, song_queue: SongQueue) -> tuple[int, list[str]]:
    """Load songs from `path` into `song_queue`. Returns (loaded_count, warnings)."""
    text = Path(path).expanduser().read_text()
    loaded = 0
    warnings: list[str] = []

    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue

        url, _, timestamp = line.partition(",")
        try:
            parsed = parse_youtube_request(url.strip(), timestamp.strip() or None)
        except InvalidYouTubeUrl as exc:
            warnings.append(f"Line {line_number}: {exc}")
            continue

        song_queue.add(parsed.video_id, parsed.url, parsed.start_seconds)
        loaded += 1

    return loaded, warnings
