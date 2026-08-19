"""Thread-safe queue of songs shared between the Flask server and the player loop."""

from __future__ import annotations

import itertools
import threading
import time
from collections import deque
from dataclasses import dataclass, field


@dataclass
class Song:
    video_id: str
    url: str
    start_seconds: int | None
    requested_by: str | None
    id: int
    added_at: float = field(default_factory=time.time)


class SongQueue:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._queue: deque[Song] = deque()
        self._ids = itertools.count(1)

    def add(self, video_id: str, url: str, start_seconds: int | None, requested_by: str | None = None) -> Song:
        song = Song(
            video_id=video_id,
            url=url,
            start_seconds=start_seconds,
            requested_by=(requested_by or None),
            id=next(self._ids),
        )
        with self._lock:
            self._queue.append(song)
        return song

    def pop_next(self) -> Song | None:
        with self._lock:
            if not self._queue:
                return None
            return self._queue.popleft()

    def snapshot(self) -> list[Song]:
        with self._lock:
            return list(self._queue)

    def __len__(self) -> int:
        with self._lock:
            return len(self._queue)
