import pytest

from power_hour.youtube import InvalidYouTubeUrl, parse_timestamp, parse_youtube_request


@pytest.mark.parametrize(
    "url,expected_id",
    [
        ("https://www.youtube.com/watch?v=dQw4w9WgXcQ", "dQw4w9WgXcQ"),
        ("https://youtu.be/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
        ("https://m.youtube.com/watch?v=dQw4w9WgXcQ&list=xyz", "dQw4w9WgXcQ"),
        ("youtube.com/watch?v=dQw4w9WgXcQ", "dQw4w9WgXcQ"),
        ("https://www.youtube.com/shorts/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
    ],
)
def test_parses_valid_urls(url, expected_id):
    result = parse_youtube_request(url)
    assert result.video_id == expected_id
    assert result.url == f"https://www.youtube.com/watch?v={expected_id}"


@pytest.mark.parametrize(
    "url",
    [
        "",
        "https://example.com/watch?v=dQw4w9WgXcQ",
        "https://www.youtube.com/",
        "not a url at all",
    ],
)
def test_rejects_invalid_urls(url):
    with pytest.raises(InvalidYouTubeUrl):
        parse_youtube_request(url)


def test_explicit_timestamp_overrides_url_param():
    result = parse_youtube_request(
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=10s",
        timestamp="1:30",
    )
    assert result.start_seconds == 90


def test_timestamp_pulled_from_url_when_not_given_explicitly():
    result = parse_youtube_request("https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=45s")
    assert result.start_seconds == 45


@pytest.mark.parametrize(
    "raw,expected",
    [
        (None, None),
        ("", None),
        ("83", 83),
        ("83s", 83),
        ("1:23", 83),
        ("1:01:01", 3661),
    ],
)
def test_parse_timestamp(raw, expected):
    assert parse_timestamp(raw) == expected


def test_parse_timestamp_rejects_garbage():
    with pytest.raises(InvalidYouTubeUrl):
        parse_timestamp("not-a-time")
