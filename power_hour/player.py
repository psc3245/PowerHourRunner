"""Plays a single YouTube video for a fixed duration using mpv.

mpv resolves YouTube links itself via its built-in yt-dlp hook, so this
module never downloads video -- it just launches mpv pointed at the URL,
lets it play for the round duration, then stops it.
"""

from __future__ import annotations

import shutil
import subprocess
import time
from pathlib import Path

from power_hour.queue_manager import Song

REQUIRED_BINARIES = ("mpv", "yt-dlp")
LOG_PATH = Path(__file__).resolve().parent.parent / "logs" / "mpv-last.log"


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
    def __init__(self, fullscreen: bool = False, screen: int | None = None) -> None:
        self.fullscreen = fullscreen
        self.screen = screen
        self._process: subprocess.Popen | None = None

    def play_for(self, song: Song, duration_seconds: float) -> None:
        """Play `song` for `duration_seconds`, always consuming the full duration
        (even if the video errors out early) so the power-hour cadence never drifts.
        """
        LOG_PATH.parent.mkdir(exist_ok=True)

        args = [
            "mpv",
            song.url,
            "--no-terminal",
            # --no-terminal suppresses mpv's normal stdout/stderr output
            # entirely, so use --log-file to still capture failures for
            # troubleshooting (e.g. "Now Playing" not appearing).
            f"--log-file={LOG_PATH}",
            "--msg-level=all=warn",
            # Show a window immediately (rather than only once video data
            # arrives) and keep it above other windows -- on macOS a
            # CLI-launched mpv doesn't reliably get focus, so without this
            # it's easy for the window to open unnoticed behind something
            # else or on the wrong display.
            "--force-window=immediate",
            "--ontop",
        ]
        if song.start_seconds:
            args.append(f"--start={song.start_seconds}")
        if self.fullscreen:
            args.append("--fs")
            if self.screen is not None:
                args.append(f"--fs-screen={self.screen}")
        else:
            args.append("--geometry=50%:50%")
            if self.screen is not None:
                args.append(f"--screen={self.screen}")

        deadline = time.monotonic() + duration_seconds
        self._process = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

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
            exit_code = self._process.poll()
            self.stop()

        if exit_code is not None and exit_code != 0:
            print(f"  mpv exited early (code {exit_code}) -- see {LOG_PATH} for details")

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
