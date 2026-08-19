"""Plays a single YouTube video for a fixed duration using mpv.

mpv resolves YouTube links itself via its built-in yt-dlp hook, so this
module never downloads video -- it just launches mpv pointed at the URL,
lets it play for the round duration, then stops it.
"""

from __future__ import annotations

import shutil
import subprocess
import time

from power_hour.queue_manager import Song

REQUIRED_BINARIES = ("mpv", "yt-dlp")


class MissingDependency(RuntimeError):
    pass


def check_dependencies() -> None:
    missing = [name for name in REQUIRED_BINARIES if shutil.which(name) is None]
    if missing:
        raise MissingDependency(
            "Missing required program(s): "
            + ", ".join(missing)
            + ". Install with 'brew install mpv yt-dlp'."
        )


class Player:
    def __init__(self, fullscreen: bool = False) -> None:
        self.fullscreen = fullscreen
        self._process: subprocess.Popen | None = None

    def play_for(self, song: Song, duration_seconds: float) -> None:
        """Play `song` for `duration_seconds`, always consuming the full duration
        (even if the video errors out early) so the power-hour cadence never drifts.
        """
        args = ["mpv", song.url, "--really-quiet", "--no-terminal"]
        if song.start_seconds:
            args.append(f"--start={song.start_seconds}")
        if self.fullscreen:
            args.append("--fs")

        deadline = time.monotonic() + duration_seconds
        self._process = subprocess.Popen(args)

        try:
            while True:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    break
                if self._process.poll() is not None:
                    time.sleep(min(remaining, 1))
                    continue
                time.sleep(min(remaining, 0.5))
        finally:
            self.stop()

    def stop(self) -> None:
        if self._process is None:
            return
        if self._process.poll() is None:
            self._process.terminate()
            try:
                self._process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self._process.kill()
        self._process = None
