# Power Hour Runner

Host a "Power Hour": one song, one minute, one drink, sixty times over.
This tool plays YouTube videos one minute at a time and hosts a local
website where anyone on your wifi can queue up the next song.

## What it does

1. Plays YouTube videos for one minute at a time (optionally starting at
   a specific timestamp), moving to the next queued song when the minute
   is up.
2. Hosts a local HTTP server where people can submit song requests --
   a YouTube link and an optional start time.
3. Runs an interactive setup menu before starting (number of rounds,
   port, fullscreen, starter playlist).
4. Serves a simple mobile-friendly webpage for song requests. Share the
   printed link with anyone on the same wifi and they can add songs from
   their phone.

## Requirements

- Python 3.10+
- [mpv](https://mpv.io/) -- plays the videos
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) -- resolves YouTube links for mpv

Install the media tools with Homebrew:

```bash
brew install mpv yt-dlp
```

Then install the Python dependencies (a virtualenv is recommended):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

Run with no arguments for the interactive setup menu:

```bash
python3 main.py
```

You'll be asked for the number of rounds, the website port, whether to
play fullscreen, and an optional starter playlist file. Once it starts,
the terminal prints a URL like `http://192.168.1.23:5000` -- share that
with everyone on the wifi so they can add songs from their phones.

To skip the menu and run non-interactively:

```bash
python3 main.py --skip-menu --rounds 60 --port 5000 --fullscreen \
  --playlist playlist.example.txt
```

If the queue ever runs dry, playback pauses and waits for the next
request rather than skipping a round.

### Starter playlists

A playlist is a plain text file, one YouTube link per line. Add a
`, mm:ss` suffix to start partway through a song. See
[`playlist.example.txt`](playlist.example.txt):

```
https://www.youtube.com/watch?v=dQw4w9WgXcQ
https://youtu.be/dQw4w9WgXcQ, 0:43
```

## Development

```bash
pip install -r requirements-dev.txt
python -m pytest
```

## Project layout

```
main.py                  entry point / CLI flags
power_hour/
  menu.py                interactive pre-run setup menu
  youtube.py              YouTube URL + timestamp parsing/validation
  queue_manager.py        thread-safe song queue
  playlist.py              starter-playlist file loader
  player.py                 mpv playback for one round
  state.py                   "now playing" state shared with the webpage
  server.py                   Flask app: request webpage + JSON API
  runner.py                    orchestrates the whole session
templates/index.html          the song-request webpage
tests/                          pytest suite
```
