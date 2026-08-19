from power_hour.playlist import load_playlist
from power_hour.queue_manager import SongQueue


def test_loads_valid_lines_and_skips_bad_ones(tmp_path):
    playlist_file = tmp_path / "songs.txt"
    playlist_file.write_text(
        "# a comment\n"
        "\n"
        "https://youtu.be/dQw4w9WgXcQ\n"
        "https://youtu.be/dQw4w9WgXcQ, 0:43\n"
        "not a valid url\n"
    )

    q = SongQueue()
    loaded, warnings = load_playlist(str(playlist_file), q)

    assert loaded == 2
    assert len(warnings) == 1
    songs = q.snapshot()
    assert songs[0].start_seconds is None
    assert songs[1].start_seconds == 43
