"""Flask app: the song-request web page and its JSON API."""

from __future__ import annotations

import logging
import socket
from pathlib import Path

from flask import Flask, jsonify, render_template, request

from power_hour.queue_manager import SongQueue
from power_hour.state import SharedState
from power_hour.youtube import InvalidYouTubeUrl, parse_youtube_request

MAX_NAME_LENGTH = 40
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def create_app(song_queue: SongQueue, shared_state: SharedState) -> Flask:
    app = Flask(__name__, template_folder=str(PROJECT_ROOT / "templates"))
    logging.getLogger("werkzeug").setLevel(logging.WARNING)

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.post("/api/songs")
    def add_song():
        payload = request.get_json(silent=True) or request.form
        url = (payload.get("url") or "").strip()
        timestamp = (payload.get("timestamp") or "").strip() or None
        requested_by = (payload.get("name") or "").strip()[:MAX_NAME_LENGTH] or None

        try:
            parsed = parse_youtube_request(url, timestamp)
        except InvalidYouTubeUrl as exc:
            return jsonify({"error": str(exc)}), 400

        song = song_queue.add(parsed.video_id, parsed.url, parsed.start_seconds, requested_by)
        return jsonify({
            "status": "queued",
            "position": len(song_queue),
            "video_id": song.video_id,
        }), 201

    @app.get("/api/queue")
    def get_queue():
        songs = song_queue.snapshot()
        return jsonify({
            "count": len(songs),
            "songs": [
                {"video_id": s.video_id, "requested_by": s.requested_by}
                for s in songs
            ],
        })

    @app.get("/api/now-playing")
    def now_playing():
        return jsonify(shared_state.snapshot())

    return app


def local_ip() -> str:
    """Best-effort guess at this machine's LAN IP, for sharing the link."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("8.8.8.8", 80))
        return sock.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        sock.close()
