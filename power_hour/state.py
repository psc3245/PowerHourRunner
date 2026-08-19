"""Shared "what's happening right now" state, read by the web page and
written by the playback loop."""

from __future__ import annotations

import threading
import time
from dataclasses import dataclass


@dataclass
class NowPlaying:
    video_id: str | None = None
    requested_by: str | None = None
    round_ends_at: float | None = None
    round_number: int = 0
    total_rounds: int = 0
    finished: bool = False


class SharedState:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._now_playing = NowPlaying()

    def set_now_playing(self, **kwargs) -> None:
        with self._lock:
            for key, value in kwargs.items():
                setattr(self._now_playing, key, value)

    def snapshot(self) -> dict:
        with self._lock:
            np = self._now_playing
            remaining = None
            if np.round_ends_at is not None:
                remaining = max(0, round(np.round_ends_at - time.time()))
            return {
                "video_id": np.video_id,
                "requested_by": np.requested_by,
                "seconds_remaining": remaining,
                "round_number": np.round_number,
                "total_rounds": np.total_rounds,
                "finished": np.finished,
            }
