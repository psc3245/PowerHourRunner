"""Orchestrates a full Power Hour session: server + playback loop."""

from __future__ import annotations

import threading
import time

from power_hour.menu import Settings
from power_hour.player import MissingDependency, Player, check_dependencies
from power_hour.playlist import load_playlist
from power_hour.queue_manager import SongQueue
from power_hour.server import create_app, local_ip
from power_hour.state import SharedState

ROUND_SECONDS = 60
POLL_SECONDS = 1


def _start_server(settings: Settings, song_queue: SongQueue, shared_state: SharedState) -> None:
    app = create_app(song_queue, shared_state)
    thread = threading.Thread(
        target=app.run,
        kwargs={"host": settings.host, "port": settings.port, "debug": False, "use_reloader": False},
        daemon=True,
    )
    thread.start()


def _wait_for_request(song_queue: SongQueue, shared_state: SharedState, stop_event: threading.Event):
    announced = False
    while not stop_event.is_set():
        song = song_queue.pop_next()
        if song is not None:
            return song
        if not announced:
            print("  (queue empty -- waiting for a song request...)")
            announced = True
        time.sleep(POLL_SECONDS)
    return None


def run(settings: Settings) -> None:
    try:
        check_dependencies()
    except MissingDependency as exc:
        print(f"\nError: {exc}")
        raise SystemExit(1)

    song_queue = SongQueue()
    shared_state = SharedState()

    if settings.playlist_path:
        try:
            loaded, warnings = load_playlist(settings.playlist_path, song_queue)
            print(f"Loaded {loaded} song(s) from {settings.playlist_path}.")
            for warning in warnings:
                print(f"  Skipped -- {warning}")
        except OSError as exc:
            print(f"Could not read playlist file: {exc}")

    _start_server(settings, song_queue, shared_state)

    ip = local_ip()
    print("\nRequest page is live! Share this with everyone on the wifi:")
    print(f"  http://{ip}:{settings.port}\n")
    print(f"Starting Power Hour: {settings.rounds} rounds, {ROUND_SECONDS}s each.\n")

    stop_event = threading.Event()
    player = Player(fullscreen=settings.fullscreen, screen=settings.screen)

    try:
        for round_number in range(1, settings.rounds + 1):
            song = _wait_for_request(song_queue, shared_state, stop_event)
            if song is None:
                break

            print(f"[{round_number}/{settings.rounds}] Playing {song.url}"
                  + (f" (from {song.start_seconds}s)" if song.start_seconds else "")
                  + (f" -- requested by {song.requested_by}" if song.requested_by else ""))

            shared_state.set_now_playing(
                video_id=song.video_id,
                requested_by=song.requested_by,
                round_ends_at=time.time() + ROUND_SECONDS,
                round_number=round_number,
                total_rounds=settings.rounds,
            )
            player.play_for(song, ROUND_SECONDS)

        shared_state.set_now_playing(finished=True, round_ends_at=None)
        print("\nPower Hour complete! Cheers.")
        print("Press Enter to shut down the request page.")
        input()
    except KeyboardInterrupt:
        print("\nStopping Power Hour early...")
        player.stop()
