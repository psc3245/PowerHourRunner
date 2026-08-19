import pytest

from power_hour.queue_manager import SongQueue
from power_hour.server import create_app
from power_hour.state import SharedState


@pytest.fixture
def client():
    app = create_app(SongQueue(), SharedState())
    app.testing = True
    return app.test_client()


def test_index_serves_html(client):
    res = client.get("/")
    assert res.status_code == 200
    assert b"Power Hour" in res.data


def test_add_song_success(client):
    res = client.post("/api/songs", json={"url": "https://youtu.be/dQw4w9WgXcQ", "name": "Pete"})
    assert res.status_code == 201
    body = res.get_json()
    assert body["video_id"] == "dQw4w9WgXcQ"
    assert body["position"] == 1


def test_add_song_rejects_bad_url(client):
    res = client.post("/api/songs", json={"url": "not a youtube link"})
    assert res.status_code == 400
    assert "error" in res.get_json()


def test_queue_endpoint_reflects_additions(client):
    client.post("/api/songs", json={"url": "https://youtu.be/dQw4w9WgXcQ"})
    res = client.get("/api/queue")
    body = res.get_json()
    assert body["count"] == 1
    assert body["songs"][0]["video_id"] == "dQw4w9WgXcQ"


def test_now_playing_defaults(client):
    res = client.get("/api/now-playing")
    body = res.get_json()
    assert body["video_id"] is None
    assert body["finished"] is False
